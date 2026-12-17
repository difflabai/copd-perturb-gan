"""Audit the individual plate records for gaps. Never change a locked comparison."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from audit import read_plates
from common import HERE, KEYS, PINS, fingerprint, load, publish, same, scope
from order import build

COLUMNS = [
    "key",
    "pert_dose",
    "rna_plate",
    "rank",
    "direct",
    "separate",
    "rest_direct",
    "rest_separate",
]
RANGE = ["key", "pert_dose"]
LEVEL = ["disease", "key", "level_uM"]


def choose(counts):
    if not counts:
        return ()
    high = max(counts)
    lower = [v for v in counts if v * 2 <= high]
    return (high, max(lower)) if lower else (high,)


def cost(t, counts):
    return (2 - len(t)) * 2 + sum(counts[u] == 1 for u in t)


def alternatives(counts):
    """All existing pairs, each old level plus a new level, or all new."""
    yield ()
    for high in sorted(counts, reverse=True):
        yield (high,)
        for low in sorted(counts, reverse=True):
            if 2 * low <= high:
                yield high, low


def cheapest(counts):
    return min(
        alternatives(counts), key=lambda t: (cost(t, counts), -len(t), *[-u for u in t])
    )


def values(t):
    return (list(t) + [np.nan, np.nan])[:2]


def inspect(q, cut, v):
    repeat = q["n"] >= 2
    if repeat:
        if len(v) != q["n"] or v.rna_plate.duplicated().any():
            raise ValueError("Missing plate")
        same(
            [
                v.direct.iloc[0],
                v.separate.iloc[0],
                v.rest_direct.iloc[0],
                v.rest_separate.iloc[0],
            ],
            [q["first"], q["first_pg"], q["later_direct"], q["later_separate"]],
        )
        if (
            v.direct.gt(cut.direct).sum() != q["hits"]
            or v.separate.gt(cut.separate).sum() != q["pg_hits"]
        ):
            raise ValueError("Hits changed")
        a = v.direct.gt(cut.direct) & v.rest_direct.gt(cut.direct)
        b = v.separate.gt(cut.separate) & v.rest_separate.gt(cut.separate)
        direct, pg = bool(a.iloc[0]), bool(b.iloc[0])
        ways_direct, ways_pg = int(a.sum()), int(b.sum())
    else:
        direct = q["first"] > cut.direct
        pg = q["first_pg"] > cut.separate
        ways_direct = ways_pg = np.nan
    return {
        "plates": q["n"],
        "direct_first": q["first"],
        "direct_rest": q["later_direct"],
        "particle_first": q["first_pg"],
        "particle_rest": q["later_separate"],
        "direct_cut": cut.direct,
        "particle_cut": cut.separate,
        "direct_hits": q["hits"],
        "particle_hits": q["pg_hits"],
        "direct_possible": direct,
        "particle_possible": pg,
        "direct_passing_splits": ways_direct,
        "particle_passing_splits": ways_pg,
        "direct_any_order": ways_direct > 0 if repeat else direct,
        "particle_any_order": ways_pg > 0 if repeat else pg,
        "direct_any_two": q["hits"] >= min(q["n"], 2),
        "particle_any_two": q["pg_hits"] >= min(q["n"], 2),
        "repeat_miss": q["all_miss"],
        "pooled_direct": q["direct"],
        "pooled_particle": q["separate"],
    }


def audit(d, cache, check):
    root = scope(d)
    source = load(HERE / "gaps.csv")
    g = source[source.disease.eq(d) & source.minimum.notna()].sort_values("key")
    old = load(root / "equal_repeats/testing.csv").set_index("key")
    files = [
        "equal_repeats/testing.csv",
        "individual_wells/plates.csv.gz",
        "individual_wells/levels.csv.gz",
        "individual_wells/cutoffs.csv",
        "quality/wells.csv.gz",
        "repurpose/contrasts.csv.gz",
    ]
    publish(d + "/reuse_files.json", {s: fingerprint(root / s) for s in files}, check)
    cut, index, p = read_plates(root)
    limits = g.set_index("key").free_peak.to_dict()
    if not g.free_peak.gt(0).all() or g.key.duplicated().any():
        raise ValueError("Invalid hold")
    ids = {k: {} for k in limits}
    for (k, u), rec in index.items():
        if k in limits and u <= limits[k]:
            ids[k][u] = rec["n"]
    wanted = {(k, u) for k, counts in ids.items() for u, n in counts.items() if n >= 2}
    name = d + "/reuse_splits.csv"
    if cache:
        # Recompute projection of each group of remaining vectors from the pinned matrix.
        v = build(d, cache)
        splits = v.loc[v.set_index(RANGE).index.isin(wanted), COLUMNS].copy()
        publish(name, splits, check)
    else:
        splits = load(HERE / name)
    cols = [*RANGE, "rank", "rna_plate"]
    splits = splits.sort_values(cols, ignore_index=True)
    orig = p[p.set_index(RANGE).index.isin(wanted)].sort_values(cols, ignore_index=True)
    if not splits[cols].equals(orig[cols]) or splits[COLUMNS].isna().any().any():
        raise ValueError("Plate keys")
    same(splits[["direct", "separate"]], orig[["direct", "separate"]])
    by = dict(list(splits.groupby(RANGE)))
    if set(by) != wanted:
        raise ValueError("Eligibility changed")
    levels, rows = [], []
    for r in g.itertuples():
        ids0 = {"disease": d, "key": r.key, "name": r.name}
        counts = ids[r.key]
        earlier = old.loc[r.key]
        main = choose(counts)
        best = cheapest(counts)
        high, low = values(main)
        high_b, low_b = values(best)
        same(
            [high, low, r.free_peak],
            [earlier.high_uM, earlier.low_uM, earlier.estimate_uM],
        )
        if (
            earlier.result != r.decision
            or earlier.coverage != r.missing
            or earlier.in_range != len(counts)
            or earlier.selected != len(main)
            or cost(main, counts) != r.minimum
            or earlier.additional_plate_readings != r.minimum
        ):
            raise ValueError("Earlier target did not reproduce")
        info = {}
        for amount in sorted(counts):
            level = inspect(index[r.key, amount], cut, by.get((r.key, amount)))
            info[amount] = level
            levels.append(
                dict(
                    **ids0,
                    level_uM=amount,
                    limit_uM=r.free_peak,
                    retained=amount in main,
                    cheapest=amount in best,
                    **level,
                )
            )
        selected = [info[a] for a in main]

        def good(flag, selected=selected):
            return all(v[flag] for v in selected)

        any_view = good("direct_possible") or good("particle_possible")
        strong = any(v["repeat_miss"] for v in selected)
        certain = bool(counts) and all(v["repeat_miss"] for v in info.values())
        flexible = any(
            any(
                v[tag]
                for tag in (
                    "direct_any_order",
                    "particle_any_order",
                    "direct_any_two",
                    "particle_any_two",
                )
            )
            for v in info.values()
        )
        model_test = pd.notna(r.pg_difference) and r.pg_difference and r.direct_open
        if model_test and (r.low in counts or r.high in counts):
            raise ValueError("First test already measured")
        if r.planned and counts:
            raise ValueError("Earlier plan needs review")
        full = int(r.minimum)
        rows.append(
            dict(
                **ids0,
                limit_uM=r.free_peak,
                observed_levels=len(counts),
                retained_levels=len(main),
                retained_upper_uM=high,
                retained_lower_uM=low,
                all_pairs=sum(len(t) == 2 for t in alternatives(counts)),
                direct_possible=good("direct_possible"),
                particle_possible=good("particle_possible"),
                already_missed=not any_view,
                required_repeat_miss=strong,
                all_levels_repeat_miss=certain,
                any_retained_order=good("direct_any_order")
                or good("particle_any_order"),
                any_two=good("direct_any_two") or good("particle_any_two"),
                any_level_can_contribute=flexible if counts else None,
                full_records=full,
                first_round=int(any_view),
                maximum=full if any_view else 0,
                cautious_maximum=0 if strong else full,
                all_repeats_maximum=0 if certain else full,
                flexible_records=cost(best, counts),
                flexible_upper_uM=high_b,
                flexible_lower_uM=low_b,
                model_first=bool(model_test),
                growth_plan=bool(r.planned),
            )
        )
    cells = pd.DataFrame(levels)
    table = pd.DataFrame(rows)
    publish(d + "/reuse_levels.csv", cells, check)
    publish(d + "/reuse.csv", table, check)
    print(
        d,
        len(table),
        len(cells),
        len(splits),
        table.already_missed.sum(),
        table.maximum.sum(),
    )


def combine(check):
    def read(name):
        return pd.concat(
            [load(HERE / d / (name + ".csv")) for d in PINS], ignore_index=True
        )

    t = read("reuse")
    m = read("reuse_levels")
    if t.duplicated(KEYS).any() or m.duplicated(LEVEL).any():
        raise ValueError("Duplicate")
    summary = []
    for d in [*PINS, "all"]:
        b = t if d == "all" else t[t.disease.eq(d)]
        c = m if d == "all" else m[m.disease.eq(d)]
        summary.append(
            dict(
                disease=d,
                comparisons=len(b),
                with_readings=b.observed_levels.gt(0).sum(),
                measured_levels=len(c),
                plates=c.plates.sum(),
                splits=c.loc[c.plates.gt(1), "plates"].sum(),
                existing_pairs=b.all_pairs.sum(),
                **{
                    k: int(b[k].sum())
                    for k in [
                        "already_missed",
                        "required_repeat_miss",
                        "all_levels_repeat_miss",
                        "full_records",
                        "first_round",
                        "maximum",
                        "cautious_maximum",
                        "all_repeats_maximum",
                        "flexible_records",
                        "model_first",
                        "growth_plan",
                    ]
                },
            )
        )
    stats = pd.DataFrame(summary)
    publish("reuse_summary.csv", stats, check)
    print(stats.to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("disease", choices=[*PINS, "all"])
    p.add_argument("--cache", type=Path)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    if args.disease == "all":
        combine(args.check)
    else:
        audit(args.disease, args.cache, args.check)

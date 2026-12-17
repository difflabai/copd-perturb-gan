"""Reconstruct blind level choices and audit binary stopping on the old plates."""

import argparse
import hashlib

import numpy as np
import pandas as pd

from common import HERE, MISSING, PAIR, PINS, fingerprint, load, publish, same, source

LEVEL = ["key", "pert_dose"]
# Indices refer to low first, high first, low rest, high rest.
ORDERS = {
    "lower": (0, 1, 2, 3),
    "higher": (1, 0, 3, 2),
    "full_lower": (0, 2, 1, 3),
    "full_higher": (1, 3, 0, 2),
}


def stop(x, z, cost, order, mode):
    possible = [True, True]
    used = 0
    for step, j in enumerate(order, 1):
        used += cost[j]
        possible[0] &= bool(x[j])
        possible[1] &= bool(z[j])
        kept = {
            "direct": possible[0],
            "generated": possible[1],
            "either": any(possible),
        }[mode]
        if not kept:
            return step, used, False
    return len(order), used, True


def read_plates(base):
    folder = base / "individual_wells"
    cut = load(folder / "cutoffs.csv").set_index("view").cutoff
    t = load(folder / "levels.csv.gz")
    t = t[t.role.eq("listed")].set_index(LEVEL)
    p = load(folder / "plates.csv.gz")
    p = p[p.key.isin(t.index.get_level_values(0))].sort_values(
        LEVEL + ["rank", "rna_plate"]
    )
    ref = p.rna_plate.map(
        lambda s: hashlib.sha256(("well-review-20261216|" + s).encode()).hexdigest()
    )
    if not ref.equals(p["rank"]) or p.duplicated(LEVEL + ["rna_plate"]).any():
        raise ValueError("Plate split")
    p["hit"] = p.direct.gt(cut.direct)
    p["pg_hit"] = p.separate.gt(cut.separate)
    if not t.index.is_unique or p[["direct", "separate"]].isna().any().any():
        raise ValueError("Invalid plate data")
    v = p.groupby(LEVEL).agg(
        n=("rna_plate", "size"),
        hits=("hit", "sum"),
        pg_hits=("pg_hit", "sum"),
        f=("direct", "first"),
        g=("separate", "first"),
    )
    q = t.join(v, how="outer", validate="1:1")
    if not q.n.eq(q.plates).all() or not q.n.ge(1).all():
        raise ValueError("Plate coverage")
    same(q.f, q["first"])
    same(q.g, q.first_pg)
    for k in ["later_direct", "later_separate"]:
        if not q[k].notna().equals(q.n.ge(2)):
            raise ValueError("Plate group")
    q["all_miss"] = (
        q.n.ge(2)
        & q.hits.eq(0)
        & q.pg_hits.eq(0)
        & q.direct.le(cut.direct)
        & q.separate.le(cut.separate)
    )
    return cut, q.to_dict("index"), p


def replay(d, base, cut, levels):
    rows = []
    a = load(base / "paired_levels/outcomes.csv")
    for t in a.itertuples():
        v = [levels[t.key, u] for u in (t.low, t.high)]
        cost = [1, 1] + [int(w["n"]) - 1 for w in v]
        x = [w[k] > cut.direct for k in ["first", "later_direct"] for w in v]
        z = [w[k] > cut.separate for k in ["first_pg", "later_separate"] for w in v]
        if min(cost) < 1 or all(x) != t.pass_direct or all(z) != t.pass_generated:
            raise ValueError("Observed outcome drift")
        row = {
            "disease": d,
            "panel": t.panel,
            "key": t.key,
            "name": t.name,
            "family": t.family,
            "low": t.low,
            "high": t.high,
            "full": sum(cost),
            "first_low": x[0],
            "first_high": x[1],
            "later_low": x[2],
            "later_high": x[3],
            "pass_direct": all(x),
            "pass_generated": all(z),
            "both": t.both,
            "warning": t.nearby_warning,
            "missed_then_positive": sum(not x[j] and x[j + 2] for j in [0, 1]),
            "missed_then_two": sum(not x[j] and v[j]["hits"] >= 2 for j in [0, 1]),
            "two_each": all(w["hits"] >= 2 for w in v),
            "discarded_two_each": all(w["hits"] >= 2 for w in v) and not all(x[:2]),
        }
        for order, seq in ORDERS.items():
            for mode, ok in [
                ("direct", all(x)),
                ("generated", all(z)),
                ("either", all(x) or all(z)),
            ]:
                n, used, verdict = stop(x, z, cost, seq, mode)
                if verdict != ok or (verdict and used != sum(cost)):
                    raise ValueError("Early stop changed a binary decision")
                row[order + "_" + mode + "_groups"] = n
                row[order + "_" + mode] = used
        rows.append(row)
    return pd.DataFrame(rows)


def match(samples, low, high, cap):
    import growth_audit as audit

    gp = audit.gp
    flags = [r for level in (low, high) for r in gp.conflicts(samples, level)]
    support = []
    details = []
    for s in (*gp.SCREENS, gp.PRISM, gp.OLD):
        _, _, a, b, call = audit.distinct(samples[s], low, high)
        if call == gp.MISSING_LEVEL:
            continue
        ceiling = max(r["upper"] for r in samples[s] if r["dose"] in (a, b))
        details.append(
            {
                "screen": s,
                "growth_low": a,
                "growth_high": b,
                "highest": ceiling,
                "call": call,
            }
        )
        if call == gp.KEPT:
            support.append((s, ceiling <= cap, a == low and b == high))
    info = {
        "distinct_screens": len(details),
        "clear_screens": len(support),
        "warning": bool(flags),
        "nearby_clear": bool(support and not flags),
        "under_peak": bool(any(t[1] for t in support) and not flags),
        "exact_growth": bool(any(t[2] for t in support) and not flags),
        "warning_sources": " | ".join(sorted({r["screen"] for r in flags})),
        "covered_sources": " | ".join(t[0] for t in support if t[1]),
    }
    return info, details


def inspect_pair(low, high, available, cut):
    levels = [available.get(i) for i in (low, high)]
    needed = [max(0, 2 - (v["n"] if v else 0)) for v in levels]
    n = int(sum(needed))
    x = all(
        v is None
        or (v["first"] > cut.direct and (v["n"] == 1 or v["later_direct"] > cut.direct))
        for v in levels
    )
    z = all(
        v is None
        or (
            v["first_pg"] > cut.separate
            and (v["n"] == 1 or v["later_separate"] > cut.separate)
        )
        for v in levels
    )
    miss = any(v and v["all_miss"] for v in levels)
    if miss and (x or z):
        raise ValueError("A miss was ignored")
    r = {
        "new": n,
        "retained": 4 - n,
        "missing_levels": sum(v is None for v in levels),
        "direct_open": x,
        "generated_open": z,
        "either_open": x or z,
        "all_miss": miss,
        "direct_first": int(x and n > 0),
        "direct_max": n if x else 0,
        "either_first": int((x or z) and n > 0),
        "either_max": n if (x or z) else 0,
    }
    for side, t in zip(["low", "high"], levels, strict=True):
        r[side + "_plates"] = t["n"] if t else 0
        for k in ["first", "later_direct", "first_pg", "later_separate", "all_miss"]:
            r[side + "_" + k] = t[k] if t else np.nan
    return r


def priority(x):
    # No outcome or model score may affect this choice.
    return x.sort_values(["new", "high", "low"], ascending=[True, False, False]).index[
        0
    ]


def possibilities(d, base, make, cut, levels, p):
    import pairs
    from fixed import LINE
    from growth_audit import gp

    if gp.SITE != d:
        raise ValueError("Wrong growth library")
    _, raw = gp.load()
    target, sources, _ = pairs.levels()
    plates = load(base / "matched_cells/plates.csv.gz")
    u = plates[plates.line.eq(LINE) & ~plates.blocked]
    ids = u.groupby(LEVEL).rna_plate.agg(frozenset).to_dict()
    truth = p.groupby(LEVEL).rna_plate.agg(frozenset).to_dict()
    g = load(base / "matched_cells/gaps.csv")
    g = g[g.lab.eq(MISSING)]
    plans = load(base / "active_parent/plans.csv")
    plans = plans[plans.kept].set_index("key")
    ledger = load(base / "equal_repeats/medicines.csv").set_index("Drug ID")
    failed = set(
        ledger.index[
            ledger["Technical coverage"].isin(
                ["Verify exposure", "Check drug identity"]
            )
        ]
    )
    options = []
    readings = []
    gaps = []
    for t in g.itertuples():
        k = t.key
        potential = pairs.choices(sources[k], t.free_peak)
        choices = [c for c in potential if len(c[-1]) >= 3]
        if len(choices) > 0 and (k in failed or t.blood_lines < 3):
            raise ValueError("Ineligible comparison")
        if bool(choices) != (t.blood_lines >= 3) or bool(t.planned) != (
            k in plans.index
        ):
            raise ValueError("Prior coverage mismatch")
        if choices and (t.blood_low, t.blood_high, t.blood_lines) != (
            choices[0][1],
            choices[0][2],
            len(choices[0][3]),
        ):
            raise ValueError("Changed primary")
        gaps.append(
            {
                "disease": d,
                "key": k,
                "supported_pairs": len(choices),
                "any_pair": len(potential),
                "max_support": pairs.counts(potential),
            }
        )
        available = {}
        for _, lo, hi, lines in choices:
            for dose in (lo, hi):
                if (k, dose) in ids:
                    if ids[k, dose] != truth.get((k, dose)):
                        raise ValueError("Mismatched plate IDs")
                    available[dose] = levels[k, dose]
                if (dose in target[k]) != (
                    dose in available and available[dose]["n"] >= 2
                ):
                    raise ValueError("Nonmatching repeats")
            ident = {"disease": d, "key": k, "name": t.name, "low": lo, "high": hi}
            info, measurements = match(raw[k], lo, hi, t.free_peak)
            readings.extend([{**ident, **row} for row in measurements])
            observed = inspect_pair(lo, hi, available, cut)
            if observed["new"] < 1:
                raise ValueError("A known pair was called unknown")
            plan = k in plans.index and (lo, hi) == (
                plans.at[k, "new_low"],
                plans.at[k, "new_high"],
            )
            options.append(
                {
                    **ident,
                    "primary": lo == t.blood_low and hi == t.blood_high,
                    "references": len(lines),
                    "free_peak": t.free_peak,
                    "fits_half": hi <= t.free_peak / 2,
                    "older_list": bool(t.changes_list),
                    "has_plan": bool(t.planned),
                    "same_plan": plan,
                    **observed,
                    **info,
                }
            )
    x = pd.DataFrame(options)
    x["cheapest"] = x.index.isin([priority(a) for k, a in x.groupby("key")])
    if not (x.groupby("key")[["primary", "cheapest"]].sum() == 1).all().all():
        raise ValueError("Ambiguous choice")
    keymerge_check = load(HERE / d / "predictions.csv")
    a = x[x.primary].sort_values("key")
    if (
        a[PAIR].to_records(index=False).tolist()
        != keymerge_check[PAIR].to_records(index=False).tolist()
    ):
        raise ValueError("Order changed")
    return x, pd.DataFrame(gaps), pd.DataFrame(readings)


def audit(d, check):
    base, make = source(d)
    cut, levels, p = read_plates(base)
    r = replay(d, base, cut, levels)
    publish(d + "/replay.csv", r, check)
    c, g, s = possibilities(d, base, make, cut, levels, p)
    publish(d + "/options.csv", c, check)
    publish(d + "/coverage.csv", g, check)
    publish(d + "/growth.csv", s, check)
    files = [
        "paired_levels/outcomes.csv",
        "matched_cells/plates.csv.gz",
        "matched_cells/pairs.py",
        "matched_cells/growth_audit.py",
        "individual_wells/levels.csv.gz",
        "individual_wells/plates.csv.gz",
        "growth_panels/panels.py",
        "extended/enrolled.csv",
        "exposure_gaps/current.csv",
        "active_parent/plans.csv",
        "equal_repeats/medicines.csv",
    ]
    files += [
        "growth_panels/" + f + ".csv"
        for f in ["prism", "earlier", "ct_drugs", "parents", "nci", "ctrp"]
    ]
    publish(
        d + "/sources.json", {file: fingerprint(base / file) for file in files}, check
    )
    print(d, len(c), "choices", len(s), "growth matches", len(r), "replays")
    print(
        c[c.primary][
            [
                "new",
                "all_miss",
                "direct_open",
                "either_open",
                "nearby_clear",
                "under_peak",
                "exact_growth",
                "direct_max",
            ]
        ]
        .sum()
        .to_dict()
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("disease", choices=PINS)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    audit(args.disease, args.check)

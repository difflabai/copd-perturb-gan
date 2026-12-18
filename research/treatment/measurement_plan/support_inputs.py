"""Locate the last usable exact matches in other cell lines for the 710 missing tests."""

import argparse
from pathlib import Path
from unittest.mock import patch

import pandas as pd

import coverage_inputs as prior
import gemma_inputs as old
from common import HERE, PINS, load, publish, scope
from coverage_scores import PENDING

OUT = HERE / "support"
ONE = "one more amount"
PLAN = "earlier test plan"
NEAR = "nearby amounts"
LEVEL = old.LEVEL


def count_lines(available, minimum):
    n = available.groupby(prior.GROUP).rna_plate.nunique().rename("plates")
    valid = n[n.ge(minimum)].reset_index()
    count = valid.groupby(LEVEL).line.nunique().rename("n").reset_index()
    return valid, count


def options(available, gaps, paired_keys, existing):
    r, c = count_lines(available, 2)
    _, unverified = count_lines(available, 1)
    rows = []
    for a in gaps.itertuples():
        trials = {}
        for k in [2, 1]:
            use = c if k == 2 else unverified
            h = use[use.key.eq(a.key)]
            n = h.set_index("pert_dose").n.to_dict()
            trials[k] = n
        two = trials[2]
        opts = sorted(two, key=lambda x: (two[x], x), reverse=True)
        previous = a.key in existing
        best = existing.get(a.key, opts[0] if opts else None)
        pair = a.key in paired_keys
        if (previous and best not in two) or (pair and not opts):
            raise ValueError("Missing reference for existing estimate")
        if pair:
            best = None
        row = {
            "key": a.key,
            "paired": pair,
            "earlier_one": previous,
            "levels": len(opts),
            "max_lines": max(two.values(), default=0),
            "at_one_uM": best,
            "references_at_one": two.get(best, 0),
            "any_plates": len(trials[1]),
        }
        for k, n in trials.items():
            row[f"span_{k}"] = bool(n and 2 * min(n) <= max(n))
        for pos, amount in [("low", a.plan_low), ("high", a.plan_high)]:
            row["plan_" + pos + "_lines"] = (
                two.get(amount, 0) if pd.notna(amount) else None
            )
        shared = 0
        if pd.notna(a.plan_low):
            eligible = r[r.key.eq(a.key)]
            low = set(eligible.loc[eligible.pert_dose.eq(a.plan_low), "line"])
            high = set(eligible.loc[eligible.pert_dose.eq(a.plan_high), "line"])
            shared = len(low & high)
        row["plan_shared_lines"] = shared if pd.notna(a.plan_low) else None
        rows.append(row)
    x = pd.DataFrame(rows)
    if (x["span_2"] != x.paired).any() or (x["span_1"] != x.paired).any():
        raise ValueError("Revisit disjoint or unrepeated reference pairs")
    return x, r


def study(d, full):
    root = scope(d)
    z = load(root / "matched_cells/cohort.csv")
    gap = load(HERE / "gaps.csv")
    g = gap[gap.disease.eq(d)][
        [
            "disease",
            "key",
            "name",
            "family",
            "inchikey",
            "missing",
            "minimum",
            "free_peak",
            "plan_low",
            "plan_high",
        ]
    ]
    base = z[z.fold.lt(0)][["key", "family", "name", "fold"]]
    if len(g.merge(base, on=["key", "family", "name"], validate="1:1")) != len(g):
        raise ValueError("Unknown family")
    valid = g[g.minimum.notna()]
    f = load(root / "growth_transfer/families.csv")
    if len(
        valid.merge(f[["key", "inchikey"]], on=["key", "inchikey"], validate="1:1")
    ) != len(valid):
        raise ValueError("Unknown parent")
    x = full.merge(
        valid[["key", "inchikey", "free_peak"]], on="inchikey", validate="m:1"
    )
    target = prior.CELLS[d]
    used = full.loc[full.line.eq(target), "rna_plate"]
    allow = ~x.line.eq(target) & ~x.rna_plate.isin(used) & ~x.blocked
    if d == "alz":
        allow &= x.line.ne("NEU")
    available = x[allow & x.pert_dose.le(x.free_peak) & x.pert_dose.le(prior.UPPER)]
    roster = old.roster(d)
    train = roster.loc[roster.comparison.eq(old.DEV), "pert_dose"]
    pairs = set(roster.loc[roster.comparison.eq(PENDING), "key"])
    earlier = (
        roster[roster.comparison.eq(old.SINGLE)].set_index("key").pert_dose.to_dict()
    )
    info, r = options(available, g, pairs, earlier)
    if (
        len(pairs) != info.paired.sum()
        or info[info.key.isin(g[g.minimum.isna()].key)].levels.sum()
    ):
        raise ValueError("Cohort mismatch")
    index = g.merge(info, on="key", validate="1:1")
    index["train_min"] = train.min()
    index["train_max"] = train.max()
    index["one_in_range"] = index.at_one_uM.between(train.min(), train.max()).where(
        index.at_one_uM.notna()
    )
    index["below_training"] = index.free_peak.lt(train.min()).where(
        index.minimum.notna()
    )
    index["fits_two_in_range"] = (
        (index.free_peak >= 2 * train.min()) & (train.max() >= 2 * train.min())
    ).where(index.minimum.notna())
    index["plan_in_range"] = (
        index.plan_low.ge(train.min()) & index.plan_high.le(train.max())
    ).where(index.plan_low.notna())
    index["status"] = "no matching line"
    index.loc[index.minimum.isna(), "status"] = "identity or exposure"
    index.loc[index.paired, "status"] = "two levels"
    index.loc[index.at_one_uM.notna(), "status"] = "one level"
    index["new_one"] = index.at_one_uM.notna() & ~index.earlier_one
    extras = index[index.new_one].rename(
        columns={"at_one_uM": "pert_dose", "references_at_one": "n"}
    )
    selected = extras[
        ["disease", "key", "name", "family", "pert_dose", "n", "free_peak"]
    ]
    wanted = r.merge(selected[LEVEL], on=LEVEL, validate="m:1")
    samples = wanted[prior.GROUP].merge(available, on=prior.GROUP, validate="1:m")
    if (
        len(wanted) != selected.n.sum()
        or not samples.sample_id.is_unique
        or set(samples.rna_plate) & set(used)
        or samples.pert_dose.le(0).any()
        or samples.pert_dose.gt(samples.free_peak).any()
    ):
        raise ValueError("Invalid samples")
    keep = prior.GROUP + [
        "sample_id",
        "project_code",
        "rna_plate",
        "rna_well",
        "pert_id",
    ]
    return (
        index,
        selected,
        samples[keep].sort_values("sample_id").assign(disease=d, panel=ONE),
    )


def source_plans(d):
    t = load(OUT / "index.csv")
    u = t[t.disease.eq(d) & t.plan_low.notna()]
    a = load(scope(d) / "matched_cells/lines.csv.gz")
    a = a[a.scope.eq("all") & a.purpose.isin(["near plan", "exact plan"])]
    x = (
        a.groupby(["key", "purpose", "low", "high"])
        .line.nunique()
        .rename("n")
        .reset_index()
    )
    v = x.merge(u, on="key", validate="1:1")
    for item in v.itertuples():
        scale = max(
            item.low / item.plan_low,
            item.plan_low / item.low,
            item.high / item.plan_high,
            item.plan_high / item.high,
        )
        if (
            scale > 1.25
            or item.n < 3
            or item.high > item.free_peak
            or item.low * 2 > item.high
            or (scale == 1) != (item.purpose == "exact plan")
            or (scale == 1 and item.n != item.plan_shared_lines)
        ):
            raise ValueError("Incorrect plan amount")
    if len(v) != len(x) or set(v[v.purpose.eq("exact plan")].key) != set(
        u[u.plan_shared_lines.ge(3)].key
    ):
        raise ValueError("Missing planned matches")
    return v


def roster(d):
    t = load(OUT / "index.csv")
    u = t[t.disease.eq(d)]
    x = u[u.new_one].copy()
    earlier = u[u.plan_low.notna()]
    cols = ["key", "name", "family"]
    tasks = [x[cols].assign(pert_dose=x.at_one_uM, comparison=ONE, side="one")]
    for side in ("low", "high"):
        tasks.append(
            earlier[cols].assign(
                pert_dose=earlier["plan_" + side], comparison=PLAN, side=side
            )
        )
    near = source_plans(d)
    for side in ("low", "high"):
        n = near[near.purpose.eq("near plan")]
        tasks.append(n[cols].assign(pert_dose=n[side], comparison=NEAR, side=side))
    a = pd.concat(tasks, ignore_index=True)
    before = old.roster(d)
    if (
        a.isna().any().any()
        or set(a.family) & set(before[before.fold.ge(0)].family)
        or a.duplicated(["comparison", *LEVEL]).any()
    ):
        raise ValueError("Contaminated roster")
    return a.sort_values(["comparison", *LEVEL], ignore_index=True)


def prompts(d):
    r = roster(d)
    with patch.object(old, "roster", lambda _: r):
        return old.prompts(d)


def build(cache, lincs, legacy, check):
    full = prior.materials(pd.read_parquet(cache / "all.parquet"), lincs, legacy, True)
    results = [study(d, full) for d in PINS]
    for key, values in zip(
        ["index", "design", "reference_samples"],
        zip(*results, strict=True),
        strict=True,
    ):
        t = pd.concat(values, ignore_index=True)
        publish(OUT / (key + ".csv"), t, check)
        print(
            key, len(t), t.sample_id.nunique() if "sample_id" in t else t.key.nunique()
        )
        if key == "index":
            print(pd.crosstab(t.disease, t.status))
    for d in PINS:
        publish(OUT / d / "roster.csv", roster(d), check)
        publish(OUT / d / "prompts.csv", prompts(d), check)
        print(d, len(roster(d)), len(prompts(d)))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ["cache", "lincs", "legacy"]:
        cli.add_argument(name, type=Path)
    cli.add_argument("--check", action="store_true")
    cli.add_argument("--workers", type=int, default=0)
    args = cli.parse_args()
    if args.workers:
        with patch.object(prior, "OUT", OUT):
            prior.fetch(args.cache, args.lincs, args.workers)
    else:
        build(args.cache, args.lincs, args.legacy, args.check)

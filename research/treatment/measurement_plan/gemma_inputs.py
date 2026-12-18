"""Inventory extra one-level tests without reading listed response values."""

import argparse
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

import coverage_inputs as prior
from common import HERE, PINS, load, publish, scope
from coverage_inputs import CELLS, GROUP, LIST, UPPER
from coverage_scores import OUTCOME, PENDING

OUT = HERE / "concentration"
LEVEL = ["key", "pert_dose"]
SINGLE = "one level"
DEV = "development"
SIZE = {"copd": 50, "osteo": 33, "alz": 7}
PAIRED = [OUTCOME, PENDING]
ROUND = "2026-12-17-matched-gemma"


def select(t, references, old):
    # Choose one concentration, never a weaker substitute for an existing eligible pair.
    by = t.groupby("key").pert_dose.agg(["min", "max"])
    if set(by[by["max"] >= by["min"] * 2].index) != set(old):
        raise ValueError("Changed paired eligibility")
    ones = t[~t.key.isin(old)].copy()
    counts = references.groupby(LEVEL).line.nunique().rename("n")
    q = ones.join(counts, on=LEVEL, validate="1:1")
    if q.n.isna().any() or q.duplicated(LEVEL).any():
        raise ValueError("Unsupported levels")
    q = q.sort_values(["key", "n", "pert_dose"], ascending=[True, False, False])
    return q.drop_duplicates("key").reset_index(drop=True)


def study(d, full):
    root = scope(d)
    f = load(root / "growth_transfer/families.csv")
    z = load(root / "matched_cells/cohort.csv")
    pk = z[z.fold.lt(0)][LIST].merge(f[["key", "inchikey"]], on="key", validate="1:1")
    ranks = load(HERE / "coverage" / d / "ranks.csv")
    old = ranks.loc[ranks.comparison.eq(OUTCOME), "key"]
    x = full.merge(pk[["key", "inchikey"]], on="inchikey", validate="m:1")
    if len(pk) != z.fold.lt(0).sum() or not x.sample_id.is_unique:
        raise ValueError("Parent ID")
    own = x.line.eq(CELLS[d])
    source = (~own) & ~x.rna_plate.isin(full.loc[full.line.eq(CELLS[d]), "rna_plate"])
    if d == "alz":
        source &= x.line.ne("NEU")
    available = x[source & ~x.blocked]
    targ = x[own & ~x.blocked]
    counts = targ.groupby(LEVEL).rna_plate.nunique().rename("actual")
    q = load(
        root / "individual_wells/levels.csv.gz", usecols=["role", *LEVEL, "plates"]
    )
    q = q[(q.role == "listed") & (q.plates >= 2)].merge(pk, on="key", validate="m:1")
    t = q.join(counts, on=LEVEL, validate="1:1")
    t = t[t.plates.eq(t.actual) & t.pert_dose.le(t.free_peak) & t.pert_dose.le(UPPER)]
    c = available.groupby(GROUP).rna_plate.nunique().rename("count").reset_index()
    r = c[c["count"] >= 2]
    a = select(t, r, old)
    wanted = r.merge(a[LEVEL], on=LEVEL, validate="m:1")
    sample = wanted[GROUP].merge(available, on=GROUP, validate="1:m")
    target = a[LEVEL].merge(targ, on=LEVEL, validate="1:m")
    if (
        len(a) != SIZE[d]
        or not a.key.is_unique
        or len(wanted) != a.n.sum()
        or not sample.sample_id.is_unique
        or set(sample.rna_plate) & set(target.rna_plate)
        or set(sample.line) & {CELLS[d]}
        or (d == "alz" and "NEU" in set(sample.line))
    ):
        raise ValueError("Wrong inputs")
    a["shared_position"] = False
    a["shared_project"] = False
    for i, k in enumerate(a.key):
        tx = target[target.key.eq(k)]
        sx = sample[sample.key.eq(k)]
        for j, h in [("project", "project_code"), ("position", "rna_well")]:
            a.loc[i, "shared_" + j] = bool(set(tx[h]) & set(sx[h]))
    a = a.drop(columns=["actual", "role"]).assign(disease=d)
    sample = (
        sample[
            GROUP + ["sample_id", "project_code", "rna_plate", "rna_well", "pert_id"]
        ]
        .sort_values("sample_id")
        .assign(disease=d, panel=SINGLE)
    )
    return a, sample


def roster(d):
    pairs = (
        load(HERE / d / "response/features.csv")
        .query("panel==@DEV")
        .assign(comparison=DEV)
    )
    held = load(HERE / "coverage" / d / "ranks.csv")
    held = held[held.comparison.isin(PAIRED)]
    extra = load(OUT / "design.csv")
    extra = extra[extra.disease.eq(d)].assign(comparison=SINGLE)
    parts = []
    for a in (pairs, held):
        for side in ("low", "high"):
            parts.append(
                a[["comparison", "key", "family", "n", side]]
                .rename(columns={side: "pert_dose"})
                .assign(side=side)
            )
    parts.append(
        extra[["comparison", "key", "family", "n", "pert_dose"]].assign(side="one")
    )
    t = pd.concat(parts, ignore_index=True)
    z = load(scope(d) / "matched_cells/cohort.csv")
    t = t.merge(
        z[["key", "family", "fold", "name"]],
        on=["key", "family"],
        how="left",
        validate="m:1",
    )
    if (
        t.isna().any().any()
        or not t.fold.ge(0).equals(t.comparison.eq(DEV))
        or t.groupby("family").fold.apply(lambda v: v.clip(lower=-1).nunique()).max()
        != 1
        or t.duplicated(["comparison", *LEVEL]).any()
        or not t.n.ge(1).all()
        or t.pert_dose.le(0).any()
    ):
        raise ValueError("Mixed folds, missing or duplicate views")
    return t.sort_values(["comparison", "key", "pert_dose"], ignore_index=True)


def prompts(d):
    family = load(scope(d) / "growth_transfer/families.csv")
    x = roster(d).drop_duplicates(LEVEL)[LEVEL].sort_values(LEVEL, ignore_index=True)
    p = x.merge(
        family[["key", "inchikey", "name"]], on="key", how="left", validate="m:1"
    )
    p["um"] = p.pert_dose.map(lambda n: np.format_float_positional(n, trim="-"))
    p["id"] = p.key + "@" + p.um
    if (
        p.isna().any().any()
        or not p.id.is_unique
        or not p.um.astype(float).eq(p.pert_dose).all()
        or not p.name.str.strip().eq(p.name).all()
    ):
        raise ValueError("Unusable prompt")
    return p


def build(cache, lincs, legacy, check):
    raw = prior.materials(pd.read_parquet(cache / "all.parquet"), lincs, legacy, True)
    jobs = []
    refs = []
    for d in PINS:
        a, r = study(d, raw)
        jobs.append(a)
        refs.append(r)
        print(d, len(a), len(r), a.n.sum(), a.n.lt(3).sum())
    publish(OUT / "design.csv", pd.concat(jobs, ignore_index=True), check)
    x = pd.concat(refs, ignore_index=True)
    publish(OUT / "reference_samples.csv", x, check)
    print("Distinct RNA profiles", x.sample_id.nunique())
    for d in PINS:
        publish(OUT / d / "roster.csv", roster(d), check)
        publish(OUT / d / "prompts.csv", prompts(d), check)
        print(d, len(roster(d)), len(prompts(d)))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for n in ("cache", "lincs", "legacy"):
        p.add_argument(n, type=Path)
    p.add_argument("--check", action="store_true")
    p.add_argument("--workers", type=int, default=0)
    args = p.parse_args()
    if args.workers:
        with patch.object(prior, "OUT", OUT):
            prior.fetch(args.cache, args.lincs, args.workers)
    else:
        build(args.cache, args.lincs, args.legacy, args.check)

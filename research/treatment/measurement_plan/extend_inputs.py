"""Restore discarded development measurements chosen by metadata alone."""

import argparse
from pathlib import Path
from unittest.mock import patch

import pandas as pd

import coverage_inputs as prior
import gemma_inputs as original
from common import HERE, PINS, load, publish, scope
from coverage_inputs import CELLS, GROUP, UPPER
from gemma_inputs import DEV, LEVEL, OUTCOME, SINGLE
from support_inputs import count_lines

OUT = HERE / "extension"
LOW = "lower"
ALL = "matched"
IDS = "a1a46f5715800dd4a25079170e44f8be1de91f20d754c2c2d7de2d6b9310acfb"
USED = "595a601751199a7df721db15a97e1241b9b1f43e1258b883eb78122be8043cdb"


def select(use, old):
    dev = old[old.comparison.eq(DEV)]
    trial = old[old.comparison.isin([OUTCOME, SINGLE])]
    if (
        use.duplicated(LEVEL).any()
        or set(dev.family) & set(old[old.fold.lt(0)].family)
        or use.fold.lt(0).any()
        or set(use.family) & set(old[old.fold.lt(0)].family)
    ):
        raise ValueError("Family or level overlap")
    lower = use.pert_dose.lt(dev.pert_dose.min())
    unseen = set(trial.pert_dose) - set(dev.pert_dose)
    x = use[lower | use.pert_dose.isin(unseen)].copy()
    x["lower"] = x.pert_dose.lt(dev.pert_dose.min())
    x["requested"] = x.pert_dose.isin(unseen)
    if len(x.merge(dev, on=LEVEL)) or not (x.lower | x.requested).all():
        raise ValueError("Reused earlier training amount")
    return x.sort_values(LEVEL, ignore_index=True)


def study(d, full):
    root = scope(d)
    fam = load(root / "growth_transfer/families.csv")
    z = load(root / "matched_cells/cohort.csv")
    dev = z[z.fold.ge(0)][["key", "name", "family", "fold"]].merge(
        fam[["key", "inchikey", "family"]], on=["key", "family"], validate="1:1"
    )
    if len(dev) != z.fold.ge(0).sum() or set(dev.family) & set(z[z.fold.lt(0)].family):
        raise ValueError("Hold out all relatives")
    x = full.merge(dev[["key", "inchikey"]], on="inchikey", validate="m:1")
    own = x.line.eq(CELLS[d])
    used = full.loc[full.line.eq(CELLS[d]), "rna_plate"]
    refs = ~own & ~x.rna_plate.isin(used) & ~x.blocked
    if d == "alz":
        refs &= x.line.ne("NEU")
    eligible = x[refs]
    target = x[own & ~x.blocked]
    good, n = count_lines(eligible, 2)
    actual = target.groupby(LEVEL).rna_plate.nunique().rename("actual")
    w = load(root / "wider_plates/levels.csv.gz", usecols=[*LEVEL, "held", "plates"])
    q = w[w.held.eq(0) & w.plates.ge(2)].merge(dev, on="key", validate="m:1")
    q = q.join(actual, on=LEVEL, validate="1:1")
    q = q[q.plates.eq(q.actual)].drop(columns=["actual", "held"])
    fullset = q.merge(n, on=LEVEL, validate="1:1")
    old = original.roster(d)
    if (
        len(fullset.merge(old[old.comparison.eq(DEV)], on=LEVEL))
        != old.comparison.eq(DEV).sum()
    ):
        raise ValueError("Missing prior families")
    selected = select(fullset, old)
    need = good.merge(selected[LEVEL], on=LEVEL, validate="m:1")
    samples = need[GROUP].merge(eligible, on=GROUP, validate="1:m")
    if (
        len(need) != selected.n.sum()
        or not samples.sample_id.is_unique
        or set(used) & set(samples.rna_plate)
        or len(samples) < 2 * len(need)
        or samples.pert_dose.gt(UPPER).any()
        or samples.pert_dose.le(0).any()
    ):
        raise ValueError("Invalid cells")
    keep = GROUP + ["sample_id", "project_code", "rna_plate", "rna_well", "pert_id"]
    return selected.assign(disease=d), samples[keep].sort_values("sample_id").assign(
        disease=d, panel=ALL
    )


def roster(d):
    t = load(OUT / "design.csv")
    x = t[t.disease.eq(d)].copy()
    # A variable number of concentrations per drug. Keep a separate label per amount.
    x["comparison"] = x.pert_dose.map(lambda k: "added " + str(k))
    return x.reset_index(drop=True)


def prompts(d):
    with patch.object(original, "roster", roster):
        return original.prompts(d)


def build(cache, lincs, legacy, check):
    full = pd.read_parquet(cache / "all.parquet")
    if prior.digest(full.sample_id) != IDS:
        raise ValueError("Different samples")
    t = full[full.pert_dose.le(UPPER)].copy()
    with patch.multiple(prior, OUT=OUT, OLD_IDS=USED):
        a = prior.materials(t, lincs, legacy, check)
    result = [study(d, a) for d in PINS]
    for k, values in zip(
        ["design", "reference_samples"], zip(*result, strict=True), strict=True
    ):
        v = pd.concat(values, ignore_index=True)
        publish(OUT / (k + ".csv"), v, check)
        print(k, len(v), v.sample_id.nunique() if "sample_id" in v else v.key.nunique())
    for d in PINS:
        x = roster(d)
        publish(OUT / d / "prompts.csv", prompts(d), check)
        print(d, len(x), x.lower.sum(), x.family.nunique(), x[x.lower].family.nunique())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for n in ["cache", "lincs", "legacy"]:
        p.add_argument(n, type=Path)
    p.add_argument("--check", action="store_true")
    p.add_argument("--instinfo", type=Path)
    p.add_argument("--workers", type=int, default=0)
    args = p.parse_args()
    if args.instinfo:
        prior.read_full(
            args.cache, args.instinfo, development=True, parents=580, expected=IDS
        )
    elif args.workers:
        with patch.object(prior, "OUT", OUT):
            prior.fetch(args.cache, args.lincs, args.workers)
    else:
        build(args.cache, args.lincs, args.legacy, args.check)

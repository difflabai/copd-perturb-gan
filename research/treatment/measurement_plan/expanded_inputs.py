"""Recover profiles outside the old feature rosters. Never use target responses for enrollment."""

import argparse
import hashlib
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

import coverage_inputs as archive
import coverage_scores as coverage
import family_fit as prior
import gemma_features as gf
import gemma_forward
import gemma_inputs as original
from common import HERE, PINS, load, publish, scope
from coverage_inputs import CELLS, GROUP, UPPER
from gemma_inputs import LEVEL
from support_inputs import count_lines

OUT = HERE / "expanded"
PLAN = "210dba0cfb448fff24187a5f7db1b864f62b66e4"
IDS = "7ec5027370d89015dc1377bb0cab959afcbe16bd6309235fa59d0e258df09963"
USED = "3d1f9f157e02a57c978d063123b8ac14b2b1a1e6ca6af4c4e51f912096a9b0a2"
MATRIX = "dc1f4d2b2a5618931effc73d2fb8109202d2e3c11da3eada1c2e14ecae0c265d"
SIZES = {
    "copd": (1305, 291, 1278, 1105, 245, 218),
    "osteo": (912, 150, 906, 668, 102, 97),
    "alz": (165, 80, 165, 128, 71, 64),
}
FIELDS = ["key", "name", "inchikey", "family"]
COLUMNS = [
    "disease",
    "panel",
    *GROUP,
    "sample_id",
    "project_code",
    "rna_plate",
    "rna_well",
    "pert_id",
]


def families():
    family = load(scope("copd") / "growth_transfer/families.csv")
    known = set()
    for d in PINS:
        if not load(scope(d) / "growth_transfer/families.csv").equals(family):
            raise ValueError("Unaligned chemical families")
        known.update(load(scope(d) / "matched_cells/cohort.csv").family)
    used = family.role.eq("development")
    dev = family[used][FIELDS]
    if (
        len(dev) != 875
        or set(dev.family) & set(family.loc[~used, "family"])
        or not family.key.is_unique
        or not family.inchikey.is_unique
    ):
        raise ValueError("Ambiguous parent or related to a listed medicine")
    return dev.assign(fresh=~dev.family.isin(known))


def index(cache, instinfo):
    sys.path.insert(0, str(scope("copd") / "matched_cells"))
    from fetch import catalogue, check

    check(instinfo)
    dev = families()
    roster = catalogue.library()
    lookup = roster.loc[roster.key.isin(dev.inchikey), ["key", "pert_id"]].rename(
        columns={"key": "inchikey"}
    )
    if set(lookup.inchikey) != set(dev.inchikey):
        raise ValueError("Unknown parent")
    cols = [
        "pert_id",
        "cell_iname",
        "pert_time",
        "pert_time_unit",
        "pert_dose",
        "pert_dose_unit",
        "pert_type",
        "qc_pass",
        "project_code",
        "rna_plate",
        "rna_well",
        "sample_id",
    ]
    tables = []
    for part in pd.read_csv(
        instinfo,
        dtype=str,
        sep="\t",
        keep_default_na=False,
        usecols=cols,
        chunksize=150000,
    ):
        a = part[part.pert_id.isin(lookup.pert_id)]
        dose = pd.to_numeric(a.pert_dose, errors="coerce")
        valid = a[
            a.pert_type.eq("trt_cp")
            & a.pert_dose_unit.eq("uM")
            & pd.to_numeric(a.pert_time, errors="coerce").eq(24)
            & a.pert_time_unit.eq("h")
            & a.qc_pass.eq("1")
            & dose.gt(0)
        ].copy()
        valid["pert_dose"] = dose.loc[valid.index]
        tables.append(valid)
    tab = (
        pd.concat(tables, ignore_index=True)
        .merge(lookup, on="pert_id", validate="m:1")
        .sort_values("sample_id")
    )
    if not tab.sample_id.is_unique or archive.digest(tab.sample_id) != IDS:
        raise ValueError("Different sample index")
    cache.mkdir(parents=True, exist_ok=True)
    tab.to_parquet(cache / "all.parquet")


def folds(d, extra):
    earlier = load(scope(d) / "matched_cells/cohort.csv")
    fam = earlier[earlier.fold.ge(0)][["family", "fold"]].drop_duplicates()
    split = fam.set_index("family", verify_integrity=True).fold.to_dict()
    pending = sorted(
        set(extra.family) - set(split),
        key=lambda f: hashlib.sha256(f"2026-12-19-expanded|{d}|{f}".encode()).digest(),
    )
    for j, chunk in enumerate(np.array_split(pending, 5)):
        split.update(dict.fromkeys(chunk, j))
    if set(extra.family) & set(earlier[earlier.fold.lt(0)].family):
        raise ValueError("Test family")
    return extra.family.map(split).astype(int)


def study(d, tab):
    dev = families()
    x = tab.merge(dev[["key", "inchikey"]], on="inchikey", validate="m:1")
    own = x.line.eq(CELLS[d])
    plates = tab.loc[tab.line.eq(CELLS[d]), "rna_plate"]
    reference = ~own & ~x.rna_plate.isin(plates) & ~x.blocked
    if d == "alz":
        reference &= x.line.ne("NEU")
    allowed = x[reference]
    good, n = count_lines(allowed, 2)
    actual = x[own & ~x.blocked].groupby(LEVEL).rna_plate.nunique().rename("actual")
    pool = load(
        scope(d) / "wider_plates/levels.csv.gz", usecols=[*LEVEL, "held", "plates"]
    )
    q = (
        pool[pool.held.eq(0) & pool.plates.ge(2)]
        .merge(dev, on="key", validate="m:1")
        .join(actual, on=LEVEL, validate="1:1")
    )
    allrows = (
        q[q.plates.eq(q.actual)]
        .drop(columns=["actual", "held"])
        .merge(n, on=LEVEL, validate="1:1")
    )
    # Recheck that adding parents does not remove a single earlier row.
    old = prior.full(d)
    earlier = allrows[allrows.key.isin(old.key)]
    keys = [*LEVEL, "family", "plates", "inchikey", "n", "name"]
    if not earlier.sort_values(LEVEL, ignore_index=True)[keys].equals(
        old.sort_values(LEVEL, ignore_index=True)[keys]
    ):
        raise ValueError("Earlier training set changed")
    extra = allrows[~allrows.key.isin(old.key)].sort_values(LEVEL, ignore_index=True)
    extra["fold"] = folds(d, extra)
    fresh = extra[extra.fresh]
    counts = (
        len(extra),
        extra.key.nunique(),
        int((~extra.family.isin(old.family)).sum()),
        len(fresh),
        fresh.key.nunique(),
        fresh.family.nunique(),
    )
    if (
        counts != SIZES[d]
        or not extra.pert_dose.between(0, 10, inclusive="right").all()
    ):
        raise ValueError("Unexpected expansion")
    need = good.merge(extra[LEVEL], on=LEVEL, validate="m:1")
    samples = need[GROUP].merge(allowed, on=GROUP, validate="1:m")
    if (
        not samples.sample_id.is_unique
        or samples.rna_plate.isin(plates).any()
        or samples.blocked.any()
        or len(need) != extra.n.sum()
    ):
        raise ValueError("Unsafe references")
    return extra.assign(disease=d), samples.assign(disease=d, panel="all")[
        COLUMNS
    ].sort_values("sample_id")


def data(d):
    x = load(OUT / "design.csv")
    a = x[x.disease.eq(d)].reset_index(drop=True)
    if (
        a.duplicated(LEVEL).any()
        or a.isna().any().any()
        or set(a.fold) != set(range(5))
    ):
        raise ValueError("Training metadata")
    return a


def roster(d):
    x = data(d)
    x["comparison"] = x.pert_dose.map(lambda k: "added " + str(k))
    return x


def prompts(d):
    with patch.object(original, "roster", roster):
        return original.prompts(d)


def infer(d, device, write):
    with patch.multiple(gemma_forward, OUT=OUT, prompts=prompts, roster=roster):
        gemma_forward.run(d, device, write)


def states(d, extra):
    if not extra[LEVEL].equals(data(d)[LEVEL]):
        raise ValueError("Prompt order")
    with patch.multiple(gf, OUT=OUT, prompts=prompts):
        return gf.directions(d, extra)


def verify_lines(d, design):
    lines = load(OUT / d / "lines.csv")
    source = load(OUT / "reference_samples.csv")
    t = source[source.disease.eq(d)]
    grouped = t.groupby(GROUP).rna_plate.nunique().rename("plates").reset_index()
    cols = [*GROUP, "plates"]
    if (
        not lines[cols].sort_values(GROUP, ignore_index=True).equals(grouped[cols])
        or not t.sample_id.is_unique
        or lines.plates.lt(2).any()
        or not np.isfinite(lines[gf.SOURCES]).all().all()
        or lines.line.eq(CELLS[d]).any()
        or d == "alz"
        and lines.line.eq("NEU").any()
        or lines.duplicated(GROUP).any()
        or len(lines) != design.n.sum()
    ):
        raise ValueError("Missing or invalid reference")
    return lines


def build(cache, lincs, legacy, check):
    tab = pd.read_parquet(cache / "all.parquet")
    if archive.digest(tab.sample_id) != IDS:
        raise ValueError("Wrong sample index")
    small = tab[tab.pert_dose.le(UPPER)].copy()
    with patch.multiple(archive, OUT=OUT, OLD_IDS=USED):
        accepted = archive.materials(small, lincs, legacy, check)
    docs = [study(d, accepted) for d in PINS]
    jobs, samples = [
        pd.concat(group, ignore_index=True) for group in zip(*docs, strict=True)
    ]
    new = jobs[jobs.fresh]
    if (
        len(jobs),
        len(new),
        new.family.nunique(),
        new.key.nunique(),
        len(samples),
        samples.sample_id.nunique(),
    ) != (2382, 1901, 239, 269, 64346, 46377):
        raise ValueError("Unexpected training or study size")
    publish(OUT / "design.csv", jobs, check)
    publish(OUT / "reference_samples.csv", samples, check)
    for d in PINS:
        publish(OUT / d / "prompts.csv", prompts(d), check)
    print(
        "Verified",
        len(jobs),
        "additional amounts and",
        samples.sample_id.nunique(),
        "reference measurements",
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    task = p.add_mutually_exclusive_group(required=True)
    task.add_argument("--index", type=Path, metavar="INSTINFO")
    task.add_argument("--build", nargs=2, type=Path, metavar=("LINCS", "LEGACY"))
    task.add_argument("--fetch", type=Path, metavar="LINCS")
    task.add_argument("--project", choices=PINS)
    task.add_argument("--infer", choices=PINS)
    p.add_argument("--device", default="cuda:0")
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    if a.index:
        index(a.cache, a.index)
    elif a.build:
        build(a.cache, *a.build, a.check)
    elif a.fetch:
        with patch.object(archive, "OUT", OUT):
            archive.fetch(a.cache, a.fetch, a.workers)
    elif a.project:
        coverage.project_sources(
            a.project, a.cache, a.check, out=OUT, expected=MATRIX, paired=False
        )
        verify_lines(a.project, data(a.project))
    else:
        infer(a.infer, a.device, not a.check)

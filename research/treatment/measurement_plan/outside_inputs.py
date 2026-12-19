"""Enroll a separate test on families outside the three earlier rosters."""

import argparse
import os
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

import coverage_inputs as ci
import coverage_scores as cs
import expanded_inputs as ei
import family_panels as fp
import matching_pairs as mp
from common import HERE, PINS, load, publish, scope
from gemma_inputs import LEVEL

PLAN = "4e91d619a8fbd40a73b46b378d49de846e9282a1"
OUT = HERE / "outside"
ALL_IDS = "a49485d60ce9f098731da171684c360a11d8e4e416869f949fc9e856b5e58d42"
SOURCE = "lab24.parquet"
BASE = ei.FIELDS[:3]
MATRIX = "c21236ffa02b1bae89d5ca527cf3da921cae7439be29ba224537c352000f0ac3"


def index(cache, instinfo):
    sys.path.insert(0, str(HERE.parent / "individual_wells"))
    from roster import check

    check(instinfo)
    cols = [
        "pert_dose",
        "pert_dose_unit",
        "pert_id",
        "pert_time",
        "pert_time_unit",
        "rna_plate",
        "rna_well",
        "sample_id",
        "pert_type",
        "cell_iname",
        "qc_pass",
        "project_code",
    ]
    data = []
    for part in pd.read_csv(
        instinfo,
        sep="\t",
        usecols=cols,
        dtype=str,
        chunksize=150000,
        keep_default_na=False,
    ):
        dose = pd.to_numeric(part.pert_dose, errors="coerce")
        keep = (
            part.pert_type.eq("trt_cp")
            & part.pert_dose_unit.eq("uM")
            & part.pert_time_unit.eq("h")
            & pd.to_numeric(part.pert_time, errors="coerce").eq(24)
            & part.qc_pass.eq("1")
            & dose.between(0, 10, inclusive="right")
        )
        data.append(part[keep].assign(pert_dose=dose[keep]))
    tab = pd.concat(data, ignore_index=True)
    if not tab.sample_id.is_unique or ci.digest(tab.sample_id) != ALL_IDS:
        raise ValueError("Different index")
    cache.mkdir(exist_ok=True, parents=True)
    tab.to_parquet(cache / SOURCE)


def roster(d, original):
    root = scope(d)
    e = load(root / "extended/enrolled.csv")
    # 'held' here is the wider plate material hold. It does not indicate a test fold.
    t = load(root / "wider_plates/levels.csv.gz", usecols=[*LEVEL, "plates", "held"])
    pool = t[
        (~t.key.isin(original.key)) & t.plates.ge(2) & t.pert_dose.le(10) & t.held.eq(0)
    ]
    ok = pool[pool.groupby("key").key.transform("size").ge(2)]
    eligible = ok.merge(e[BASE], on="key", validate="m:1")
    if (
        len(eligible) != len(ok)
        or set(eligible.inchikey) & set(original.inchikey)
        or eligible.duplicated(LEVEL).any()
    ):
        raise ValueError("Earlier or ambiguous parent")
    return eligible


def lines(d, t, q):
    target = t.line.eq(ci.CELLS[d])
    on = t[target & ~t.blocked].groupby(LEVEL).rna_plate.nunique().rename("actual")
    held = set(t.loc[target, "rna_plate"])
    keep = ~target & ~t.rna_plate.isin(held) & ~t.blocked
    if d == "alz":
        keep &= t.line.ne("NEU")
    other = t[keep]
    good, n = ei.count_lines(other, 2)
    x = q.join(on, on=LEVEL, validate="1:1")
    x = x[x.plates.eq(x.actual)].merge(n, on=LEVEL, validate="1:1")
    good = good.merge(x[LEVEL], on=LEVEL, validate="m:1")
    grid = fp.grids(good)
    pairs = []
    for low, high in mp.primary(d).index:
        matched = fp.matched(grid, low, high, 1).get((low, high), {})
        for k, cells in matched.items():
            if len(cells) >= 3:
                pairs.append((k, low, high, "|".join(sorted(cells))))
    questions = pd.DataFrame(pairs, columns=["key", "low", "high", "available"])
    take = pd.concat(
        [questions[["key", s]].rename(columns={s: "pert_dose"}) for s in mp.DOSES],
        ignore_index=True,
    ).drop_duplicates()
    design = x.merge(take, on=LEVEL, validate="1:1")[
        [*BASE, "pert_dose", "n", "plates"]
    ]
    ask = good.merge(design[LEVEL], on=LEVEL, validate="m:1")
    samples = other.merge(ask[ci.GROUP], on=ci.GROUP, validate="m:1")
    if (
        len(ask) != design.n.sum()
        or samples.rna_plate.isin(held).any()
        or not samples.sample_id.is_unique
        or set(design.key) != set(questions.key)
        or len(design) != len(take)
    ):
        raise ValueError("Incorrect references")
    return design, questions, samples.assign(disease=d, panel="all")[ei.COLUMNS]


def families(original, trial, raw, metadata, labels):
    from rdkit import Chem, rdBase

    sys.path.insert(0, str(HERE.parent / "mechanisms"))
    import enrol

    reg = pd.read_parquet(
        Path(os.environ["TARGETS"]) / "drug_molecule",
        columns=["id", "canonicalSmiles", "inchiKey"],
    )
    base = original.merge(reg, left_on="key", right_on="id", validate="1:1", how="left")
    if not base.inchiKey.equals(base.inchikey) or len(base) != 1642:
        raise ValueError("Incomplete exclusion list")
    id_map = trial[BASE].drop_duplicates().sort_values("key", ignore_index=True)
    if not id_map.key.is_unique or not id_map.inchikey.is_unique:
        raise ValueError("Ambiguous assignments")
    records = raw[["key", "pert_id", "inchikey"]].drop_duplicates()
    cards = records.merge(
        metadata[["pert_id", "canonical_smiles"]], on="pert_id", validate="1:m"
    )
    if set(records.pert_id) != set(cards.pert_id):
        raise ValueError("Missing material")
    with rdBase.BlockLogs():
        cards["smiles"] = cards.canonical_smiles.map(enrol.parent_structure)
        cards["recomputed"] = cards.smiles.map(
            lambda s: Chem.MolToInchiKey(Chem.MolFromSmiles(s)) if s else ""
        )
        invalid = set(
            cards.loc[
                cards.recomputed.ne(cards.inchikey)
                | cards.groupby("key").smiles.transform("nunique").ne(1),
                "key",
            ]
        )
        base["smiles"] = base.canonicalSmiles.map(enrol.parent_structure)
        valid = (
            cards[~cards.key.isin(invalid)].drop_duplicates("key").sort_values("key")
        )
        joined = pd.concat(
            [base[["key", "smiles"]], valid[["key", "smiles"]]], ignore_index=True
        )
        if not joined.key.is_unique or joined.smiles.eq("").any():
            raise ValueError("Duplicate or unresolved structure")
        joined["component"] = enrol.component_labels(joined.smiles)
    joined["family"] = joined.groupby("component").key.transform("min")
    old = joined.iloc[: len(original)]
    y = id_map.merge(
        joined.iloc[len(original) :][["key", "smiles", "family"]],
        on="key",
        how="left",
        validate="1:1",
    )
    if not y.family.isna().equals(y.key.isin(invalid)):
        raise ValueError("Lost family")
    y["name"] = y.name.str.strip().str.lower()
    conflict = set(records.loc[records.pert_id.isin(labels), "key"])
    y["status"] = np.select(
        [
            y.family.isna(),
            y.family.isin(old.family),
            y.key.isin(conflict),
            y.name.duplicated(False),
        ],
        ["unresolved", "related", "label", "ambiguous name"],
        default="eligible",
    )
    return y


def build(cache, lincs, legacy, check):
    sys.path.insert(0, str(HERE.parent / "matched_cells"))
    sys.path.insert(0, str(HERE.parent / "lincs"))
    import catalogue
    from materials_audit import VALID, cell_ids, parents

    original = load(scope("copd") / "growth_transfer/families.csv")
    study = {d: roster(d, original) for d in PINS}
    lookup = pd.concat(
        [t[BASE] for t in study.values()], ignore_index=True
    ).drop_duplicates()
    if not lookup.key.is_unique or not lookup.inchikey.is_unique:
        raise ValueError("Different compound labels across projects")
    raw = pd.read_parquet(cache / SOURCE)
    if ci.digest(raw.sample_id) != ALL_IDS or not raw.sample_id.is_unique:
        raise ValueError("Incorrect sample index")
    names = catalogue.library()[["pert_id", "key"]].rename(columns={"key": "inchikey"})
    data = raw.merge(names, on="pert_id", validate="m:1").merge(
        lookup, on="inchikey", validate="m:1"
    )
    if (
        data.groupby(["rna_plate", "rna_well"])[["inchikey", "pert_dose", "cell_iname"]]
        .nunique()
        .max()
        .max()
        > 1
        or data.groupby("rna_plate").project_code.nunique().max() > 1
    ):
        raise ValueError("Mixed well or project")
    data["line"] = data.cell_iname.map(cell_ids(lincs))
    if data.line.isna().any():
        raise ValueError("Unknown cell")
    mat = parents(data, lincs, legacy)
    publish(OUT / "parents.csv", mat, check)
    data["hold"] = ~data.pert_id.map(mat.set_index("pert_id").decision).isin(VALID)
    data["blocked"] = data.groupby(ci.GROUP).hold.transform("max")
    sections = {d: lines(d, data, q) for d, q in study.items()}
    jobs = pd.concat([a[0] for a in sections.values()], ignore_index=True)
    labels = set().union(
        *(set(load(scope(d) / "wider_plates/labels.csv").pert_id) for d in PINS)
    )
    book = families(
        original,
        jobs,
        data[data.key.isin(jobs.key)],
        catalogue.read("compoundinfo_beta.txt"),
        labels,
    )
    publish(OUT / "eligibility.csv", book, check)
    used = book[book.status.eq("eligible")]
    print(
        "family exclusions",
        book.status.value_counts().to_dict(),
        "families",
        used.family.nunique(),
    )
    allrows = []
    allsamples = []
    for d, (tab, checks, observations) in sections.items():
        design = tab[[*LEVEL, "n", "plates"]].merge(
            used.drop(columns="status"), on="key", validate="m:1"
        )
        design = design.assign(disease=d, fold=-1).sort_values(LEVEL, ignore_index=True)
        rows = observations[observations.key.isin(design.key)].sort_values(
            "sample_id", ignore_index=True
        )
        q = checks[checks.key.isin(design.key)].sort_values(
            ["key", *mp.DOSES], ignore_index=True
        )
        if (
            design.duplicated(LEVEL).any()
            or not rows.sample_id.is_unique
            or design.n.min() < 3
        ):
            raise ValueError("Coverage changed")
        publish(OUT / d / "amounts.csv", q, check)
        allrows.append(design)
        allsamples.append(rows)
        print(
            d,
            len(design),
            design.key.nunique(),
            design.family.nunique(),
            len(q),
            len(rows),
        )
    design = pd.concat(allrows, ignore_index=True)
    samples = pd.concat(allsamples, ignore_index=True)
    print("measurements", len(samples), samples.sample_id.nunique(), len(design))
    publish(OUT / "design.csv", design, check)
    publish(OUT / "reference_samples.csv", samples, check)


def panel(d):
    book = load(OUT / "design.csv")
    q = book.loc[book.disease.eq(d)].reset_index(drop=True)
    if (
        not q.fold.eq(-1).all()
        or q.isna().any().any()
        or q.duplicated(LEVEL).any()
        or set(q.family) & set(load(scope(d) / "growth_transfer/families.csv").family)
    ):
        raise ValueError("Invalid test panel")
    return q


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--index", type=Path)
    mode.add_argument("--build", nargs=2, type=Path, metavar=("LINCS", "LEGACY"))
    mode.add_argument("--fetch", type=Path)
    mode.add_argument("--project", choices=PINS)
    p.add_argument("--check", action="store_true")
    p.add_argument("--workers", type=int, default=6)
    a = p.parse_args()
    if a.index:
        index(a.cache, a.index)
    if a.build:
        build(a.cache, *a.build, a.check)
    if a.fetch:
        with patch.object(ci, "OUT", OUT):
            ci.fetch(a.cache, a.fetch, a.workers)
    if a.project:
        cs.project_sources(
            a.project, a.cache, a.check, out=OUT, expected=MATRIX, paired=False
        )

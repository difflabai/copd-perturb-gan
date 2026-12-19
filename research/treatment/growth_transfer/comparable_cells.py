"""Separate the Sanger test and training cell lines within each series."""

import argparse
import hashlib
import os
from pathlib import Path

import pandas as pd

import comparable_data as data
import sanger as sa
from comparable_data import DESIGN, KEY, OUT, PHASE, save

DIR = Path("cells")
HALF = ["A", "B"]
HASH = "split-20261219|"
PARTS = (*sa.RUN, "CONC")
ID = "SANGER_MODEL_ID"
DEDUP = list(PARTS)


def cached(series, role):
    return Path(os.environ["GROW"]) / f"{role}-{series}.parquet"


def subset(series, which):
    t = pd.read_csv(
        OUT / f"series{series}/design.csv",
        float_precision="round_trip",
        keep_default_na=False,
        dtype={"DURATION": str},
    )
    return t[t.role.eq(which)].copy()


def plates(folder, series, role):
    if role not in ("development", "layout", "listed"):
        raise ValueError("Unknown request")
    sa.verify(folder, sa.FILES)
    a = data.materials(folder)
    control, _, _, _ = PHASE[series]
    if role == "layout":
        keep = a
    else:
        keep = a[a.role.eq(role)]
    q = sa.library(folder, series, set(keep.DRUG_ID), role != "layout")
    q = q[q.control.eq(control)]
    if set(q.DRUG_ID) - set(keep.DRUG_ID):
        raise ValueError("Unexpected labels")
    if role == "layout":
        design = data.select(
            sa.summary(q, a)[0].drop(columns=["ptc", "A549", "THP1", "below", "raw"]),
            series,
        )
        p = data.match(design, q)
    else:
        p = data.match(subset(series, role), q)
    if (
        p.duplicated([*DEDUP, "SCAN_ID"]).any()
        or p.groupby("SCAN_ID")[ID].nunique().max() != 1
    ):
        raise ValueError("Mismatched plate positions")
    return p


def prepare(folder, series):
    for scope in ("layout", "development"):
        p = plates(folder, series, scope)
        f = cached(series, scope)
        tmp = f.with_suffix(".partial")
        p.to_parquet(tmp, index=False)
        os.replace(tmp, f)
        print(series, scope, len(p), p[ID].nunique(), p.SCAN_ID.nunique(), flush=True)
        del p


def allocation(ids):
    names = sorted(
        set(ids), key=lambda v: hashlib.sha256((HASH + v).encode()).hexdigest()
    )
    if not names or not all(s.startswith("SIDM") for s in names):
        raise ValueError("Check cell IDs")
    return pd.DataFrame({ID: names, "half": [HALF[i % 2] for i in range(len(names))]})


def attach(t, assign):
    p = t.merge(assign, on=ID, how="left", validate="m:1")
    if (
        len(t) != len(p)
        or p.half.isna().any()
        or p.groupby(["series", "SCAN_ID"]).half.nunique().max() != 1
    ):
        raise ValueError("Cell or scan overlap")
    return p


def by_half(table, plates, half):
    keys = [*sa.RUN, "level"]
    q = table[[*DESIGN, *sa.RUN]].copy()
    p = plates[plates.half.eq(half)]
    z = data.endpoints(p).rename(columns={"CONC": "level"})
    return q.merge(z, on=keys, how="left", validate="1:1")


def build(check):
    cells = allocation(
        v
        for i in PHASE
        for v in pd.read_parquet(cached(i, "layout"), columns=[ID])[ID].unique()
    )
    save(DIR / "lines.csv", cells, check)
    summary = []
    studies = []
    train = []
    for i in PHASE:
        layout = attach(pd.read_parquet(cached(i, "layout")), cells)
        t = attach(pd.read_parquet(cached(i, "development")), cells)
        if set(t.DRUG_ID) & set(subset(i, "listed").DRUG_ID):
            raise ValueError("Role mismatch")
        for role in ("listed", "development"):
            z = subset(i, role)
            cov = z[DESIGN + ["DRUG_ID", "n"]].rename(columns={"n": "total"})
            for h in HALF:
                u = by_half(z, layout, h)
                if not z[KEY].reset_index(drop=True).equals(u[KEY]):
                    raise ValueError("Changed layout order")
                cov[h] = u.n.fillna(0).to_numpy(dtype=int)
                if role == "development":
                    q = by_half(z, t, h)
                    q["warning"] = (
                        q.ptc.lt(80).astype(float).where(q.n.ge(100) & q.ptc.notna())
                    )
                    q["half"] = h
                    if (q.n.fillna(0) > u.n.fillna(0)).any():
                        raise ValueError("Extra cell")
                    train.append(q)
            if not (cov.A + cov.B).eq(cov.total).all():
                raise ValueError("Changed sample size")
            cov["both"] = (cov.A >= 100) & (cov.B >= 100)
            cov["series"] = i
            studies.append(cov)
        held = layout[layout.DRUG_ID.isin(subset(i, "listed").DRUG_ID)]
        for target, source in [("A", "B"), ("B", "A")]:
            x = held[held.half.eq(target)]
            y = t[t.half.eq(source)]
            if set(x.SCAN_ID) & set(y.SCAN_ID) or set(x[ID]) & set(y[ID]):
                raise ValueError("Overlapping sample")
            summary.append(
                {
                    "series": i,
                    "test": target,
                    "training": source,
                    "test_cells": x[ID].nunique(),
                    "training_cells": y[ID].nunique(),
                    "test_scans": x.SCAN_ID.nunique(),
                    "training_scans": y.SCAN_ID.nunique(),
                    "shared_cells": 0,
                    "shared_scans": 0,
                }
            )
    design = pd.concat(studies, ignore_index=True)
    saved = pd.concat(train, ignore_index=True)
    save(DIR / "coverage.csv", pd.DataFrame(summary), check)
    save(DIR / "training.csv", saved, check)
    save(DIR / "design.csv", design, check)
    a = design[design.role.eq("listed") & design.both]
    print(
        a.groupby("series").agg({"key": "nunique", "family": "nunique", "both": "size"})
    )
    print(
        saved[saved.warning.notna()]
        .groupby(["series", "half"])
        .agg({"key": "nunique", "family": "nunique", "warning": ["size", "sum"]})
    )


def cases():
    t = data.archive_read(OUT / DIR / "design.csv")
    if (
        t.duplicated(KEY).any()
        or not (t.A + t.B).eq(t.total).all()
        or not t.both.eq(t[HALF].min(axis=1).ge(100)).all()
    ):
        raise ValueError("Broken split")
    return t[t.role.eq("listed") & t.both].copy()


def source(target):
    if target not in HALF:
        raise ValueError("Unknown split")
    a = data.archive_read(OUT / DIR / "training.csv")
    v = a[a.half.ne(target)].copy()
    if (
        not v.half.eq(HALF[1 - HALF.index(target)]).all()
        or len(v) != 428
        or not v.role.eq("development").all()
        or v.duplicated(KEY).any()
    ):
        raise ValueError("Wrong cells")
    if (
        not v.warning.notna().equals(v.n.ge(100) & v.ptc.notna())
        or not v[v.warning.notna()].warning.eq(v[v.warning.notna()].ptc.lt(80)).all()
    ):
        raise ValueError("Wrong label")
    t, _, q = data.inputs()
    return t, v.assign(panel="disjoint"), q


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    m = p.add_mutually_exclusive_group(required=True)
    m.add_argument("--prepare", type=int, choices=PHASE)
    m.add_argument("--build", action="store_true")
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    if a.prepare:
        prepare(Path(os.environ["PRISM"]), a.prepare)
    else:
        build(a.check)

"""Recover masked questions and training-only growth measurements from GDSC."""

import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

import sanger as sa
from assemble import KEY, join, read
from locked import verify_inputs
from results_io import read as archive_read

PLAN = "ea2db0de9bf6c700a6d4046fc99907c77eb6139c"
HERE = Path(__file__).resolve().parent
OUT = HERE / "comparable"
FIRST, SECOND, OTHER = "NCI and CTRP", "Sanger", "GDSC1"
GROUPS = [FIRST, SECOND, OTHER]
PHASE = {1: ("NC-0", OTHER, 286, 401), 2: ("NC-1", SECOND, 142, 192)}
DESIGN = ["key", "name", "family", "role", "sites", "source", "level", "prism_level"]
RAW = ["key", "source", "level"]


def stamp(f):
    with Path(f).open("rb") as h:
        return hashlib.file_digest(h, "sha256").hexdigest()


def save(path, v, check):
    p = OUT / path
    if isinstance(v, pd.DataFrame):
        b = v.to_csv(index=False, float_format="%.17g", lineterminator="\n").encode()
    else:
        b = (json.dumps(v, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    if p.suffix == ".gz":
        b = gzip.compress(b, mtime=0)
    if check:
        if p.read_bytes() != b:
            raise ValueError("Stale " + str(path))
    else:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b)


def materials(folder):
    v = read(folder / "screened_compounds_rel_8.5_inchi.csv")
    z = read("families.csv")
    g = read("prism_features.csv.gz")
    z = z[z.role.isin(["development", "listed"]) & z.key.isin(g.key)]
    a = v.merge(z, left_on="INCHI_KEY", right_on="inchikey", validate="m:1")
    a = a[a.CHEMBL_ID.eq(a.key)].sort_values("DRUG_ID").reset_index(drop=True)
    a = a[[*DESIGN[:5], "DRUG_ID", "INCHI_KEY", "CHEMBL_ID", "DRUG_NAME"]]
    if (
        not a.DRUG_ID.is_unique
        or a.groupby("key").family.nunique().max() != 1
        or len(a) != 135
    ):
        raise ValueError("Sanger identities changed")
    return a


def precision(t):
    # The previous layouts and grids are stored with 15 significant digits.
    return t.map(lambda value: float(format(value, ".15g")))


def select(table, series):
    control, _, dev, test = PHASE[series]
    q = table[
        (table.n >= 100) & table.control.eq(control) & table.series.eq(series)
    ].copy()
    q["level"] = precision(q.level)
    t = join(q, read("prism_features.csv.gz")).sort_values(KEY).reset_index(drop=True)
    if (
        t.role.value_counts().to_dict() != {"development": dev, "listed": test}
        or t.duplicated(KEY).any()
    ):
        raise ValueError("Unexpected questions")
    if series == 2:
        expected = read("sanger.csv")
        actual = t.loc[t.role.eq("listed"), DESIGN].reset_index(drop=True)
        pd.testing.assert_frame_equal(actual, expected, check_exact=True)
    return t


def endpoints(plates):
    # Use the earlier order of aggregation. An exclusion can leave zero usable plates.
    grp = [*sa.RUN, "CONC"]
    by = plates.groupby([*grp, *sa.CELL], as_index=False).pct.median()
    if by.duplicated([*grp, "SANGER_MODEL_ID"]).any():
        raise ValueError("Repeated cell")
    out = by.groupby(grp).agg(ptc=("pct", "median"), n=("pct", "count")).reset_index()
    out["CONC"] = precision(out.CONC)
    return out


def match(assignment, plate):
    x = plate[plate.DRUG_ID.isin(assignment.DRUG_ID)].copy()
    q = assignment[[*sa.RUN, "level"]].rename(columns={"level": "CONC"})
    if q.duplicated().any():
        raise ValueError("Ambiguous level")
    x["CONC"] = precision(x.CONC)
    return x.merge(q, how="inner", on=[*sa.RUN, "CONC"], validate="m:1")


def summaries(q, taken, x):
    out = []
    for panel, keep in (("matched", x), ("disjoint", x[~x.SCAN_ID.isin(taken)])):
        if panel == "disjoint" and set(keep.SCAN_ID) & taken:
            raise ValueError("Shared scan")
        a = q[DESIGN + sa.RUN].merge(
            endpoints(keep).rename(columns={"CONC": "level"}),
            how="left",
            on=[*sa.RUN, "level"],
            validate="1:1",
        )
        a["warning"] = np.where(
            a.n.ge(100) & a.ptc.notna(), a.ptc.lt(80).astype(int), np.nan
        )
        out.append(a.assign(panel=panel))
    return pd.concat(out, ignore_index=True)


def fetch(folder, series, check):
    verify_inputs()
    sa.verify(folder, sa.FILES)
    a = materials(folder)
    control, _, _, _ = PHASE[series]
    # Layout includes both roles, but the raw result aggregation below sees only development.
    p = sa.library(folder, series, set(a.DRUG_ID), False)
    layout = sa.summary(p, a)[0].drop(columns=["ptc", "A549", "THP1", "below", "raw"])
    q = select(layout, series)
    train = q[q.role.eq("development")]
    held = q[q.role.eq("listed")]
    if set(train.family) & set(held.family) or set(train.DRUG_ID) & set(held.DRUG_ID):
        raise ValueError("Crossed family")
    masks = p[p.control.eq(control)]
    eval_layout = match(held, masks)
    taken = set(eval_layout.SCAN_ID)
    allowed = set(train.DRUG_ID)
    del p, masks
    plates = sa.library(folder, series, allowed, True)
    if set(plates.DRUG_ID) - allowed:
        raise ValueError("Held label")
    x = match(train, plates[plates.control.eq(control)])
    data = summaries(train, taken, x)
    shared = set(x.SCAN_ID) & taken
    coverage = {
        "series": series,
        "control": control,
        "training": len(train),
        "test": len(held),
        "available": int(data.loc[data.panel.eq("matched"), "warning"].count()),
        "disjoint": int(data.loc[data.panel.eq("disjoint"), "warning"].count()),
        "held_scans": len(taken),
        "training_scans": x.SCAN_ID.nunique(),
        "shared_scans": len(shared),
        "held_scans_sha256": hashlib.sha256(
            "\n".join(map(str, sorted(taken))).encode()
        ).hexdigest(),
    }
    save(f"series{series}/training.csv", data, check)
    save(f"series{series}/design.csv", q, check)
    save(f"series{series}/coverage.json", coverage, check)
    print(coverage, flush=True)


def inputs():
    verify_inputs()
    train = read("development.csv")
    held = read("holdout.csv").assign(test=FIRST)
    extra = []
    tests = [held]
    for series in (2, 1):
        sub = OUT / f"series{series}"
        des = archive_read(sub / "design.csv")
        view = archive_read(sub / "training.csv")
        for key in ("matched", "disjoint"):
            a = view[view.panel.eq(key)].reset_index(drop=True)
            pd.testing.assert_frame_equal(
                a[DESIGN],
                des.loc[des.role.eq("development"), DESIGN].reset_index(drop=True),
            )
            if (
                not a.warning.notna().equals(a.n.ge(100) & a.ptc.notna())
                or not a.loc[a.warning.notna(), "warning"]
                .eq(a.ptc.loc[a.warning.notna()].lt(80))
                .all()
            ):
                raise ValueError("Invalid development response")
        tests.append(
            des.loc[des.role.eq("listed"), DESIGN].assign(test=PHASE[series][1])
        )
        extra.append(view)
    test = pd.concat(tests, ignore_index=True)
    other = pd.concat(extra, ignore_index=True)
    if (
        set(test.family) & (set(train.family) | set(other.family))
        or test.duplicated(KEY).any()
        or test.shape != (1505, 9)
        or not test.role.eq("listed").all()
        or not other.role.eq("development").all()
    ):
        raise ValueError("Changed test or development overlap")
    if "warning" in test or "ptc" in test:
        raise ValueError("Unexpected test labels")
    return train, other, test


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("series", type=int, choices=PHASE)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    fetch(Path(os.environ["PRISM"]), a.series, a.check)

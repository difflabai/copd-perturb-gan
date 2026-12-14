"""Audit GSE133513 metadata without opening expression values."""

import argparse
import csv
import gzip
import hashlib
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
PATIENT = "pdeair/GSE133513_series_matrix.txt.gz"
RNO = "pdeair/GSE126981_series_matrix.txt.gz"
TPM = "pdeair/GSE126981_normalized_tpm.txt.gz"
GSK = "pdeair/GSE106710_series_matrix.txt.gz"
FIB = "pdeair/GSE297400_series_matrix.txt.gz"
DERM = "pdeair/GSE297400_rawcounts.csv.gz"
MAP = "hgnc_complete_set.txt"
CHIP = "cessation/GPL570.annot.gz"
DIGESTS = {
    PATIENT: "5d06f233521c67a5db13100b9226b2d06bd47ea43704108d1ecbd17358a1e780",
    RNO: "c321d9c55878c629b9fbcdc391122a053c661e44da6e1273e8b9b3099729ae9d",
    TPM: "0b6c81e43e8e830a5e68cb6b4afda0f7f9cf87ea7e53840845539911f7515e8b",
    GSK: "e5c8241f0a72f8a2f78a2a58a73ec93beac23d4d0c652cdaef3a77b0bf968010",
    FIB: "691a3b0591f37954b3f4280dc0a61948ddb5ec54f1221299ea927faaccdc941b",
    DERM: "b2d38f233b9a793da2c42f4481efeeec51db3a0e4286abc73fd1c8cd657b2b85",
    MAP: "806c55f9a3527fe220c9d99846677181534529f1231c76e97c015eaa51b96eed",
    CHIP: "d7cd44352127b1e34f3a720ebea86093ef255a38f1612a85a2962b71bde8f394",
}
DOSES = ["High dose", "Mid dose"]
PL = "Placebo"
PRE = "Pre-dose"
POST = "Post-dose"
TISSUES = ["Sputum", "Blood"]


def source(data, key):
    f = data / key
    if hashlib.sha256(f.read_bytes()).hexdigest() != DIGESTS[key]:
        raise ValueError("Unexpected source " + key)
    return f


def save(name, frame, write):
    b = frame.to_csv(index=False, float_format="%.15g", lineterminator="\n").encode()
    f = HERE / name
    compact = name.endswith(".gz")
    if write:
        f.write_bytes(gzip.compress(b, mtime=0) if compact else b)
    elif (gzip.decompress(f.read_bytes()) if compact else f.read_bytes()) != b:
        raise ValueError(name + " mismatch")


def fields(f):
    meta = {}
    with gzip.open(f, "rt") as stream:
        for row in csv.reader(stream, delimiter="\t"):
            if not row:
                continue
            if row[0] == "!series_matrix_table_begin":
                break
            if row[0].startswith("!Sample_"):
                meta.setdefault(row[0][8:], []).append(row[1:])
    return meta


def info(meta):
    idx = meta["geo_accession"][0]
    if len(set(idx)) != len(idx):
        raise ValueError("Duplicate accession")
    cols = {}
    for row in meta["characteristics_ch1"]:
        name = row[0].split(": ", 1)[0]
        if name in cols or any(not v.startswith(name + ": ") for v in row):
            raise ValueError(name)
        cols[name] = [v[len(name) + 2 :] for v in row]
    return pd.DataFrame(cols, index=idx)


def clean(d):
    cols = ["person", "treatment", "period", "tissue"]
    repeated = d.duplicated(cols, keep=False)
    conflict = d.groupby("person").age.transform("nunique").ne(1)
    if d.isna().any().any() or d.eq("").any().any():
        raise ValueError("Empty metadata")
    keep = ~(conflict | d.person.isin(d.loc[repeated, "person"]))
    safe = d[keep].drop(columns="age")
    counts = {
        "arrays": len(d),
        "ids": d.person.nunique(),
        "discordant_age": d[conflict].person.nunique(),
        "repeated_ids": d[repeated].person.nunique(),
        "repeated_cells": len(d[repeated].drop_duplicates(cols)),
        "excluded_arrays": (~keep).sum(),
        "clean_ids": safe.person.nunique(),
    }
    if safe.duplicated(cols).any() or not d.index.is_unique:
        raise ValueError("Ambiguous rows")
    return safe, counts


def cohort(data):
    m = fields(source(data, PATIENT))
    raw = info(m).rename(
        columns={
            "patient id": "person",
            "time point": "period",
            "patient age (years)": "age",
        }
    )
    if (
        set(raw.treatment) != {*DOSES, PL}
        or set(raw.period) != {PRE, POST}
        or set(raw.tissue) != set(TISSUES)
        or len(raw) != 495
        or len(raw.columns) != 5
    ):
        raise ValueError("Unknown labels")
    full = check_source(raw, m["source_name_ch1"][0])
    safe, counts = clean(raw)
    safe = safe.assign(full=full.loc[safe.index])
    assert counts == {
        "arrays": 495,
        "ids": 57,
        "discordant_age": 7,
        "repeated_ids": 4,
        "repeated_cells": 4,
        "excluded_arrays": 68,
        "clean_ids": 50,
    }
    counts.update(
        incomplete_source=int((~full).sum()), incomplete_kept=int((~safe.full).sum())
    )
    if counts["incomplete_source"] != 18:
        raise ValueError("Source label changed")
    return raw, safe, counts


def check_source(raw, labels):
    complete = []
    for row, label in zip(raw.itertuples(), labels, strict=True):
        fields = label.split("_")
        expected = [row.treatment, row.period, row.tissue]
        if len(fields) == 1:
            fields = ["NA", "NA", *fields]
        if (
            len(fields) != 3
            or fields[-1] != row.tissue
            or any(x != y and x != "NA" for x, y in zip(fields, expected, strict=True))
        ):
            raise ValueError("Conflicting sample descriptor")
        complete.append(fields == expected)
    return pd.Series(complete, index=raw.index)


def samples(d, tissue, dose):
    if tissue not in TISSUES or dose not in DOSES:
        raise ValueError("Bad contrast")
    rows = []
    for who, x in d[d.tissue == tissue].groupby("person"):
        pos = {(r.treatment, r.period): r.Index for r in x.itertuples()}
        if len(pos) != len(x):
            raise ValueError("Multiple arrays")
        if not {(dose, POST), (PL, POST)} <= set(pos):
            continue
        options = tuple(v for (a, b), v in pos.items() if b == PRE)
        rows.append(
            {
                "person": who,
                "a": pos[dose, POST],
                "b": pos[PL, POST],
                "ua": (pos[dose, PRE],) if (dose, PRE) in pos else options,
                "ub": (pos[PL, PRE],) if (PL, PRE) in pos else options,
                "strict": (dose, PRE) in pos and (PL, PRE) in pos,
                "any_pre": bool(options),
            }
        )
    return pd.DataFrame(rows).set_index("person", verify_integrity=True)


def counts(data, write):
    raw, safe, audit = cohort(data)
    groups = ["tissue", "treatment", "period"]
    sizes = pd.concat(
        [
            g.groupby(groups).size().rename(key)
            for g, key in [(raw, "all_arrays"), (safe, "unambiguous_arrays")]
        ],
        axis=1,
    )
    save("arrays.csv", sizes.reset_index(), write)
    save("audit.csv", pd.DataFrame([audit]), write)
    rows = []
    for dose in DOSES:
        both = {t: samples(safe, t, dose) for t in TISSUES}
        for t, y in both.items():
            other = both[TISSUES[1 - TISSUES.index(t)]]
            rows.append(
                {
                    "dose": dose,
                    "tissue": t,
                    "post": len(y),
                    "any_pre": y.any_pre.sum(),
                    "complete": y.strict.sum(),
                    "also_full_source": samples(safe[safe.full], t, dose).strict.sum(),
                    "both_tissues": len(
                        y[y.strict].index.intersection(other[other.strict].index)
                    ),
                }
            )
    table = pd.DataFrame(rows)
    assert table.complete.tolist() == [
        17,
        31,
        16,
        33,
    ] and table.both_tissues.tolist() == [14, 14, 13, 13]
    save("paired.csv", table, write)
    print(table.to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("data", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    counts(a.data, a.write)

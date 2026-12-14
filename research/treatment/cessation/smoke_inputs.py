"""Frozen lung RNA weights and de-identified inputs from three airway studies."""

import argparse
import csv
import gzip
import hashlib
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY / "decline"))
import participants as pp

FILES = {
    "GSE83364_series_matrix.txt.gz": "394fd75be9512cdba890fe243bd62b0f21e5455669a9ef55f39c631278297cdd",
    "GSE7895_series_matrix.txt.gz": "3192d4c72488c2f5fb93d9d1411f8d6745d0e063553a32f71cd81717b2b4d5d7",
    "GPL96.annot.gz": "88e0b22362bac779eb220b3b185c80faa6510a92b9358eaad159a561ab4351c4",
}
WEIGHTS = {
    "current_v17/recon_vectors.csv.gz": "7a3e3954173b98138df8843874dd90da09a296bc4e4e206cb984dfff01734db9",
    "mechanisms/direction.csv": "d13d96e2ec365d5e1ae1460b09a603207ac2fa60e0fc4dd91fc0d07a139bae8c",
    "decline/mapping.csv": "50db84750d47c915866ba5fbd54a8d45fb55d5429db7a71be5105c9aec750723",
}
AXES = ["separate", "conditional", "direct", "empirical"]
WEEKS = [0, 4, 8, 16, 24]
POSITIVE = ["CYP1A1", "CYP1B1", "NQO1", "AKR1C1", "AHRR"]


def save(filename, table, write):
    raw = table.to_csv(index=False, float_format="%.11g", lineterminator="\n").encode()
    dst = HERE / filename
    if write:
        dst.write_bytes(raw)
    elif dst.read_bytes() != raw:
        raise ValueError("Reproduction failure in " + filename)


def validate(root, manifest):
    for name, expected in manifest.items():
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Mismatch {name}")


def directions():
    validate(STUDY, WEIGHTS)
    r = pd.read_csv(
        STUDY / "current_v17/recon_vectors.csv.gz",
        index_col="gene",
        keep_default_na=False,
    )
    expected = {f"pair{j}-{k}" for j in range(4) for k in AXES}
    if set(r) != expected or not r.index.is_unique or r.shape != (23623, 16):
        raise ValueError("Unexpected folds")
    full = pd.DataFrame({k: r.filter(regex="-" + k + "$").mean(axis=1) for k in AXES})
    locked = pd.read_csv(
        STUDY / "mechanisms/direction.csv",
        index_col="gene",
        keep_default_na=False,
        na_values={"direct": [""]},
    )
    if not locked.index.is_unique or locked.direct.notna().sum() != 899:
        raise ValueError("Landmarks changed")
    np.testing.assert_allclose(
        full.direct.reindex(locked.index),
        locked.direct,
        rtol=1e-12,
        atol=1e-12,
        equal_nan=True,
    )
    return full, locked.dropna().index


def read_matrix(file, n, m, *, allow_empty=False):
    with gzip.open(file, "rt") as stream:
        fields = {}
        for row in csv.reader(stream, delimiter="\t"):
            if not row:
                continue
            if row[0] == "!series_matrix_table_begin":
                break
            if row[0].startswith("!Sample_"):
                fields.setdefault(row[0][8:], []).append(row[1:])
        x = pd.read_csv(
            stream,
            sep="\t",
            index_col="ID_REF",
            comment="!",
            keep_default_na=allow_empty,
        )
    if (
        x.shape != (n, m)
        or not x.index.is_unique
        or not x.columns.is_unique
        or list(x) != fields["geo_accession"][0]
        or not np.isfinite(
            (x.dropna(axis=1, how="all") if allow_empty else x).to_numpy(float)
        ).all()
    ):
        raise ValueError("RNA matrix mismatch")
    return fields, x.T


def keyed(rows):
    d = {}
    for row in rows:
        key = row[0].split(": ", 1)[0]
        if key in d or not all(s.startswith(key + ": ") for s in row):
            raise ValueError("Malformed characteristic")
        d[key] = [s[len(key) + 2 :] for s in row]
    return pd.DataFrame(d)


def nasal(src):
    f, x = read_matrix(src / "GSE83364_series_matrix.txt.gz", 19741, 33)
    m = keyed(f["characteristics_ch1"])
    m.index = x.index
    m = m.rename(
        columns={
            "patient id": "id",
            "time in weeks": "week",
            "rna integrity number (rin)": "rin",
        }
    )
    m.loc[:, ["id", "gender"]] = m[["id", "gender"]].astype(str)
    for field in ("age", "week", "rin"):
        m[field] = pd.to_numeric(m[field])
    title = [
        f"{r.id}{'Quit' if r.week else 'smoker'}_{r.week}wk" for r in m.itertuples()
    ]
    if (
        set(m.tissue) != {"nasal epithelium"}
        or set(f["platform_id"][0]) != {"GPL15034"}
        or title != f["title"][0]
        or m.id.nunique() != 8
        or set(m.week) != set(WEEKS)
        or m.week.eq(0).sum() != 8
        or m.duplicated(["id", "week"]).any()
        or m.groupby("id").gender.nunique().max() != 1
        or m.groupby("id").size().min() < 2
    ):
        raise ValueError("Unexpected times or participants")
    if not x.columns.str.fullmatch(r"\d+_at").all():
        raise ValueError("Probe syntax")
    return m, x


def bronchial(src):
    f, x = read_matrix(src / "GSE7895_series_matrix.txt.gz", 22283, 104)
    status, info = f["characteristics_ch1"]
    pattern = r"Age:(\d+)(?: Packyears:([\d.]+))?(?: Time Since Quit Smoking \(months\):([\d.]+))?"
    rows = []
    for label, s, t in zip(status, info, f["title"][0], strict=True):
        if not re.fullmatch(re.escape(label) + r", Sample \d+", t):
            raise ValueError("Incorrect exposure")
        match = re.fullmatch(pattern, s)
        if not match:
            raise ValueError("Covariates")
        age, pack, months = match.groups()
        rows.append(
            [
                label.split()[0].lower(),
                int(age),
                float(pack) if pack else np.nan,
                float(months) if months else np.nan,
            ]
        )
    m = pd.DataFrame(rows, columns=["status", "age", "pack", "months"], index=x.index)
    if (
        m.status.value_counts().to_dict() != {"current": 52, "former": 31, "never": 21}
        or set(f["platform_id"][0]) != {"GPL96"}
        or len(set(f["title"][0])) != 104
        or not (m.months.notna() == m.status.eq("former")).all()
        or not (m.pack.isna() == m.status.eq("never")).all()
    ):
        raise ValueError("Unexpected smoking cohorts")
    return m, x, annotation(src / "GPL96.annot.gz")


def annotation(path):
    with gzip.open(path, "rt") as stream:
        skip = next(
            i + 1 for i, r in enumerate(stream) if r.strip() == "!platform_table_begin"
        )
    probes = pd.read_csv(
        path,
        skiprows=skip,
        sep="\t",
        comment="!",
        usecols=["ID", "Gene ID"],
        dtype=str,
        keep_default_na=False,
        quoting=csv.QUOTE_NONE,
    )
    fetch = probes.set_index("ID", verify_integrity=True)["Gene ID"]
    fetch = fetch[fetch.str.fullmatch(r"\d+")] + "_at"
    return fetch


def mapped(x, dictionary):
    if not x.columns.is_unique or not dictionary.index.is_unique:
        raise ValueError("Repeated probe or annotation")
    matched = dictionary.reindex(x.columns).dropna()
    y = x[matched.index].T
    y.index = matched.to_numpy()
    y = y.groupby(level=0).mean().T
    if not np.isfinite(y.values).all() or not y.index.equals(x.index):
        raise ValueError("RNA values")
    return y


def training_smoke(x, m):
    if not x.index.equals(m.index) or not m.index.is_unique:
        raise ValueError("Participant order")
    ref = x[m.copd.eq(0)]
    current = m.loc[ref.index, "current"].eq(1)
    if not 0 < current.sum() < len(ref):
        raise ValueError("Missing exposure class")
    return ref[current].mean(axis=0) - ref[~current].mean(axis=0)


def load_data(data, rebuild=False):
    src = data / "cessation"
    validate(src, FILES)
    directions()
    n, a = nasal(src)
    b, y, fetch = bronchial(src)
    z, c, _ = pp.arrays(data / pp.GEO)
    # Keep just the common identifier dictionary. Raw matrices are external.
    path = HERE / "extra_symbols.csv"
    key = pp.symbols(None)
    need = (set(a.columns) | set(fetch)).difference(key.index)
    if not z.columns.is_unique or not key.index.isin(z.columns).all():
        raise ValueError("Invalid mapping")
    if rebuild:
        all_symbols = pp.symbols(data / pp.HGNC)
        pd.testing.assert_series_equal(
            key.sort_index(),
            all_symbols.reindex(key.index).sort_index(),
            check_names=False,
        )
        extra = (
            all_symbols[all_symbols.index.isin(need)].rename_axis("probe").sort_index()
        )
        save(path.name, extra.reset_index(), True)
    extra = pd.read_csv(
        path, index_col="probe", keep_default_na=False, dtype=str
    ).symbol
    key = pd.concat([key, extra])
    if not key.index.is_unique or not key.is_unique or not set(extra.index) <= need:
        raise ValueError("Nonunique dictionary")
    g = fetch.map(key)
    results = {
        "nasal": (n, mapped(a, key)),
        "bronchial": (b, mapped(y, g)),
        "copd": (c, mapped(z, key)),
    }
    for p, (m, x) in results.items():
        if not m.index.equals(x.index) or not m.index.is_unique:
            raise ValueError(p)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--rebuild", action="store_true")
    opts = parser.parse_args()
    full, genes = directions()
    for name, (m, x) in load_data(opts.data, opts.rebuild).items():
        print(
            name,
            x.shape,
            len(x.columns.intersection(full.index)),
            len(x.columns.intersection(genes)),
            x.columns.intersection(POSITIVE).tolist(),
        )
        if name == "nasal":
            print(m.groupby("week").rin.agg(["count", "median"]))
            print(m.groupby("id").size().value_counts())
        if name == "bronchial":
            print(m.groupby("status")[["age", "pack", "months"]].median())
        if name == "copd":
            print(m.groupby(["copd", "current"]).size())

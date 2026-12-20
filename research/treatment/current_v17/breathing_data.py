"""Aggregate only the public LungMAP pools. No linked individual records or mixture inference."""

import argparse
import csv
import gzip
from pathlib import Path

import h5py
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from scipy.stats import rankdata

from breathing_predict import (
    AIR,
    ALL,
    ARRAY,
    AT,
    CLASSES,
    GPL,
    H5,
    META,
    PANEL,
    lock,
    save,
    source,
)

CATS = (
    "pool",
    "meta_sample",
    "sex",
    "cell_state",
    "copd_status",
    "cancer_status",
    "smoking_status",
)
FEV = "fev1_percent_predicted"
RATIO = "fev1_fvc_ratio"
AGE = "age_years"
PACK = "smoking_pack_years"
CLINICAL = (FEV, RATIO, AGE, PACK, "gold_ordinal")
AT2 = "Alveolar type 2"
BRANCHES = [
    "Airway basal",
    "Multiciliated (Bronchioles)",
    "Multiciliated (axonemal)",
    "Club (Trachea & Bronchus)",
    "Goblet",
]
TYPES = ("pooled", "log", "equal")
SHAPES = {AT: (15479, 309580), AIR: (3487, 68960), ALL: (48022, 957290)}
CACHE = "lungmap.npz"


def categorical(field):
    ids = field["codes"][:]
    names = field["categories"].asstr()[:]
    if ids.min() < 0 or ids.max() >= len(names) or len(set(names)) != len(names):
        raise ValueError("Uncertain annotation")
    return names[ids]


def included(df):
    sub = df.loc[df.copd_status.eq("COPD") & df.cancer_status.eq("no cancer")].copy()
    if (
        not sub.smoking_status.eq("former").all()
        or not sub.smoking_status__homogeneous.all()
        or sub.groupby("pool", observed=True)[["sex", *CLINICAL]]
        .nunique(dropna=False)
        .ne(1)
        .any()
        .any()
        or not np.isfinite(sub[list(CLINICAL)]).all().all()
        or not sub[PACK].gt(0).all()
        or sub.meta_sample.nunique() != 104
        or sub.groupby("meta_sample").pool.nunique().ne(1).any()
    ):
        raise ValueError("Ambiguous status, group or clinical endpoint")
    tab = sub.drop_duplicates("pool").set_index("pool").sort_index()[["sex", *CLINICAL]]
    if len(tab) != 10 or tab.sex.value_counts().to_dict() != {"F": 5, "M": 5}:
        raise ValueError("Changed severity panel")
    return sub, tab


def metadata(file, archive):
    labels = pd.read_csv(
        source(archive, META),
        sep="\t",
        keep_default_na=False,
        float_precision="round_trip",
    )
    names = labels.set_index("meta_sample", verify_integrity=True)
    obs = file["obs"]
    df = pd.DataFrame({k: categorical(obs[k]) for k in CATS})
    for k in (*CLINICAL, "smoking_status__homogeneous", "n_counts", "n_cells"):
        df[k] = obs[k][:]
    if (
        len(df) != 83416
        or len(names) != 178
        or df.pool.nunique() != 18
        or df.n_cells.sum() != 1662470
        or not df.n_cells.isin([10, 15, 20]).all()
        or df.cell_state.nunique() != 50
        or set(df.meta_sample) != set(names.index)
    ):
        raise ValueError("Wrong metacell release")
    counts = df.groupby("meta_sample", sort=False).size().loc[names.index]
    np.testing.assert_array_equal(counts, names.n_metacells)
    aligned = names.loc[df.meta_sample]
    for k in ("pool", "copd_status", "cancer_status"):
        np.testing.assert_array_equal(aligned[k], df[k])
    np.testing.assert_array_equal(aligned.Sex.str[0], df.sex)
    np.testing.assert_allclose(
        aligned[list(CLINICAL)], df[list(CLINICAL)], atol=1e-9, rtol=1e-12
    )
    return included(df)


def annotate(sub, tab):
    names = pd.Index(sorted(sub.meta_sample.unique()))
    meta = sub.drop_duplicates("meta_sample").set_index("meta_sample").loc[names]
    pool = tab.index.get_indexer(meta.pool)
    if min(pool) < 0 or not np.array_equal(np.unique(pool), np.arange(10)):
        raise ValueError("Bad pool membership")
    parts = {
        AT: sub.cell_state.eq(AT2),
        AIR: sub.cell_state.isin(BRANCHES),
        ALL: pd.Series(True, index=sub.index),
    }
    summary = []
    lookup = []
    for key in CLASSES:
        sample = sub.loc[parts[key]]
        n = (len(sample), int(sample.n_cells.sum()))
        if n != SHAPES[key] or set(sample.meta_sample) != set(names):
            raise ValueError("Unbalanced sample coverage")
        x = sample.groupby("pool").size()
        summary.append(
            {
                "view": key,
                "pools": len(x),
                "groups": len(names),
                "metacells": n[0],
                "nuclei": n[1],
                "min_metacells": x.min(),
                "max_metacells": x.max(),
            }
        )
        assignment = np.full(83416, -1, dtype=int)
        assignment[sample.index] = names.get_indexer(sample.meta_sample)
        lookup.append(assignment)
    return pd.DataFrame(summary), np.stack(lookup), pool


def sums(mtx, obs, lookup, genes, n, chunk=1024):
    # Sparse batches keep the 667 million entries out of RAM. Sum reads
    # before normalizing. Use all genes for the library denominator.
    ptr = mtx["indptr"][:]
    if (
        tuple(mtx.attrs["shape"]) != (83416, 36212)
        or len(ptr) != 83417
        or ptr[0] != 0
        or np.any(np.diff(ptr) <= 0)
        or lookup.shape != (3, 83416)
        or not ptr[-1] == len(mtx["data"]) == len(mtx["indices"])
    ):
        raise ValueError("Unexpected matrix")
    counts = np.zeros((3, n, 36212), dtype=np.float64)
    ref = obs["n_counts"][:].astype(float)
    for start in range(0, len(ref), chunk):
        end = min(len(ref), start + chunk)
        bounds = slice(ptr[start], ptr[end])
        x = mtx["data"][bounds].astype(np.float64)
        idx = mtx["indices"][bounds]
        if (
            not np.isfinite(x).all()
            or (x < 0).any()
            or (x != np.floor(x)).any()
            or idx.min() < 0
            or idx.max() >= counts.shape[2]
        ):
            raise ValueError("Expected raw counts")
        z = csr_matrix(
            (x, idx, ptr[start : end + 1] - ptr[start]), shape=(end - start, 36212)
        )
        np.testing.assert_array_equal(z.sum(axis=1).A1, ref[start:end])
        for a, v in enumerate(lookup[:, start:end]):
            keep = np.flatnonzero(v >= 0)
            if not len(keep):
                continue
            weights = csr_matrix(
                (np.ones(len(keep)), (v[keep], keep)), shape=(n, len(v))
            )
            counts[a] += (weights @ z).toarray()
    if not np.all(counts.sum(axis=2) > 0):
        raise ValueError("Empty tissue profile")
    for a, v in enumerate(lookup):
        include = v >= 0
        np.testing.assert_array_equal(
            counts[a].sum(axis=1),
            np.bincount(v[include], weights=ref[include], minlength=n),
        )
    return counts[:, :, genes], counts.sum(axis=2)


def profiles(counts, libraries, pool):
    ranks = rankdata(counts, axis=1, method="average") / counts.shape[1]
    weights = (np.unique(pool)[:, None] == pool).astype(float)
    if (
        (counts < 0).any()
        or not np.isfinite(counts).all()
        or not np.all(libraries >= counts.sum(1))
        or not np.all(libraries > 0)
    ):
        raise ValueError("Invalid counts")
    total = weights @ counts
    return {
        "pooled": rankdata(total, axis=1, method="average") / counts.shape[1],
        "log": np.log1p(10000 * total / (weights @ libraries)[:, None]),
        "equal": weights @ ranks / weights.sum(axis=1, keepdims=True),
    }


def build(archive):
    genes = lock()["genes"]
    with h5py.File(source(archive, H5)) as file:
        sub, tab = metadata(file, archive)
        summary, lookup, pool = annotate(sub, tab)
        index = pd.Index(file["var/gene_symbols"].asstr()[:])
        j = index.get_indexer(genes)
        if not index.is_unique or j.min() < 0:
            raise ValueError("Missing gene")
        raw, library = sums(file["X"], file["obs"], lookup, j, len(pool))
    parts = {
        "genes": genes,
        "sex": tab.sex.to_numpy(dtype=str),
        **{k: tab[k].to_numpy(float) for k in CLINICAL},
    }
    for i, key in enumerate(CLASSES):
        for name, x in profiles(raw[i], library[i], pool).items():
            parts[f"{key}_{name}"] = x
    return parts, summary


def inventory(parts):
    expected = {
        "genes",
        "sex",
        *CLINICAL,
        *(f"{k}_{s}" for k in CLASSES for s in TYPES),
    }
    if set(parts) != expected:
        raise ValueError("Unknown fields")
    from lung_data import digest

    np.testing.assert_array_equal(parts["genes"], lock()["genes"])
    for k, v in parts.items():
        if k not in ("genes", "sex") and (
            v.shape != ((10,) if k in CLINICAL else (10, PANEL))
            or not np.isfinite(v).all()
        ):
            raise ValueError("Wrong dimensions")
    return {k: digest(v) for k, v in parts.items()}


def cached(folder):
    with np.load(folder / CACHE, allow_pickle=False) as data:
        parts = {k: data[k] for k in data.files}
    save("inputs.json", inventory(parts), True)
    return parts


def read_frame(path, marker):
    with gzip.open(path, "rt") as f:
        for line in f:
            if line.strip().lower() == marker:
                return pd.read_csv(
                    f, sep="\t", comment="!", keep_default_na=False, index_col=0
                )
    raise ValueError("Missing table")


def sorted_cells(archive):
    series = source(archive, ARRAY)
    table = read_frame(series, "!series_matrix_table_begin")
    probes = read_frame(source(archive, GPL), "!platform_table_begin")["Gene symbol"]
    header = {}
    with gzip.open(series, "rt") as f:
        for row in csv.reader(f, delimiter="\t"):
            if not row:
                continue
            if row[0] == "!series_matrix_table_begin":
                break
            if row[0] == "!Sample_geo_accession":
                ids = row[1:]
            if row[0] == "!Sample_characteristics_ch1":
                header[row[1].split(": ", 1)[0]] = [
                    v.split(": ", 1)[1] for v in row[1:]
                ]
    if (
        list(table) != ids
        or len(set(header["number"])) != 6
        or set(header["cell type"]) != {"Alveolar epithelial type II"}
        or not probes.index.is_unique
        or not table.index.is_unique
    ):
        raise ValueError("Source alignment")
    np.testing.assert_allclose(
        np.array(header["smoking history (pack-years)"], float),
        [30, 40, 127.5, 1.5, 0, 0],
    )
    case = np.asarray(header["disease state"])
    np.testing.assert_array_equal(case, ["COPD"] * 3 + ["non-COPD"] * 3)
    symbol = probes[probes.str.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.\-]*")]
    raw = table.astype(float).groupby(symbol.reindex(table.index)).mean()
    genes = pd.Index(lock()["genes"]).intersection(raw.index, sort=False)
    if len(genes) < 8000 or not np.isfinite(raw.to_numpy()).all():
        raise ValueError("Insufficient probe coverage")
    return (
        genes,
        rankdata(raw.loc[genes].T.to_numpy(), axis=1) / len(genes),
        (case == "COPD").astype(int),
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive", type=Path)
    cli.add_argument("cache", type=Path)
    cli.add_argument("--check", action="store_true")
    a = cli.parse_args()
    if a.cache.resolve().is_relative_to(Path(__file__).resolve().parents[3]):
        cli.error("Keep source data outside git")
    a.cache.mkdir(parents=True, exist_ok=True)
    parts, counts = build(a.archive)
    if a.check:
        prev = cached(a.cache)
        for k, v in parts.items():
            np.testing.assert_array_equal(prev[k], v)
    else:
        with (a.cache / CACHE).open("xb") as f:
            np.savez_compressed(f, **parts)
    save("inputs.json", inventory(parts), a.check)
    save("coverage.csv", counts, a.check)
    print(counts.to_string(index=False), flush=True)
    print("Sorted cell panel", len(sorted_cells(a.archive)[0]))

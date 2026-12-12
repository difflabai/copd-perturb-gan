"""Read GPL17692 and the untreated basal series without opening the quercetin response."""

import argparse
import csv
import gzip
import hashlib
import io
import re
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "current_v17"))
from v17 import DIM, Space

BASAL = "GSE137557"
BASAL_HASH = "19126f01230f3e3a4d7189405b1906514b55ce41a3796ccf6d0bb73e394e476a"
N_FOLDS = 4


@lru_cache(maxsize=1)
def annotations(folder):
    # Stop at the end of the platform. Later parts of the SOFT family contain samples.
    with (folder / "GPL17692.txt").open() as f:
        for line in f:
            if line.strip() == "!platform_table_begin":
                break
        header = next(f).rstrip("\n").split("\t")
        i = header.index("gene_assignment")
        assert header[0] == "ID"
        pairs = {}
        for line in f:
            if line.startswith("!platform_table_end"):
                break
            row = line.split("\t", i + 1)
            terms = [entry.split(" // ") for entry in row[i].split(" /// ")]
            symbols = {
                a[1].strip().upper()
                for a in terms
                if len(a) > 1 and a[1].strip() not in {"", "---"}
            }
            if len(symbols) == 1:
                assert row[0] not in pairs
                pairs[row[0]] = next(iter(symbols))
    assert len(pairs) > 15000
    return pd.Series(pairs, name="gene")


def matrix(folder, name, expected):
    path = folder / (name + "_series_matrix.txt.gz")
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError("Series matrix has changed")
    text = gzip.decompress(path.read_bytes()).decode()
    meta, values = text.split("!series_matrix_table_begin")

    def field(key):
        line = next(x for x in meta.splitlines() if x.startswith(key + "\t"))
        return next(csv.reader([line], delimiter="\t"))[1:]

    tbl = pd.read_csv(
        io.StringIO(values.strip().split("!series_matrix_table_end")[0]),
        sep="\t",
        index_col=0,
    )
    assert tbl.index.is_unique and list(tbl.columns) == field("!Sample_geo_accession")
    assert set(field("!Sample_platform_id")) == {"GPL17692"}
    mapping = pd.Series(tbl.columns, index=field("!Sample_title"))
    assert mapping.index.is_unique
    tbl.columns = mapping.index
    tbl.index = tbl.index.astype(str)
    assert np.isfinite(tbl.to_numpy()).all()
    pct = float(np.percentile(tbl.to_numpy(), 99))
    if pct > 100:
        assert tbl.min().min() > 0
        tbl = np.log2(tbl)
    genes = tbl.groupby(annotations(folder).reindex(tbl.index)).mean()
    digest = hashlib.sha256(genes.to_csv(float_format="%.10g").encode()).hexdigest()
    print(
        name,
        len(tbl),
        "probes",
        len(genes),
        "symbols",
        len(genes.columns),
        "arrays",
        "p99",
        round(pct, 3),
        digest,
        flush=True,
    )
    return mapping, genes, tbl


@lru_cache(maxsize=1)
def untreated(folder):
    ids, genes, probe = matrix(folder, BASAL, BASAL_HASH)
    names = {}
    for s in genes:
        group = re.fullmatch(r"Basal cells - (?:COPD|Normal) \[([NC]\d+)\]", s)
        if group:
            names[s] = group[1]
    ids = ids.loc[list(names)].rename(index=names)
    labels = sorted(ids.index, key=lambda n: (n.startswith("C"), int(n[1:])))
    ids = ids.loc[labels]
    assert (
        len(ids) == ids.index.nunique() == 16
        and ids.index.str.startswith("C").sum() == 8
    )
    return ids, genes.rename(columns=names)[labels], probe.rename(columns=names)[labels]


def split():
    for i in range(N_FOLDS):
        omit = np.arange(2 * i, 2 * i + 2)
        remaining = np.setdiff1d(np.arange(8), omit)
        yield "pair" + str(i), remaining, omit


def spaces(folder):
    _, genes, _ = untreated(folder)
    donor = np.arange(16)
    y = np.repeat([0, 1], 8)
    x = genes.T
    for name, train, test in split():
        idx = np.r_[train, train + 8]
        hold = np.r_[test, test + 8]
        features = (
            x.iloc[idx]
            .var(axis=0)
            .sort_values(ascending=False, kind="stable")
            .head(256)
            .index
        )
        raw = x[features].to_numpy()
        center = raw[idx].mean(axis=0)
        _, singular, axes = np.linalg.svd(raw[idx] - center, full_matrices=False)
        sd = singular[:DIM] / np.sqrt(len(idx) - 1)
        assert np.all(sd > 0)
        dual = axes[:DIM].T / sd
        coord = (raw - center) @ dual
        np.testing.assert_allclose(np.cov(coord[idx].T), np.eye(DIM), atol=1e-7)
        space = Space(
            name,
            coord.astype(np.float32),
            y,
            donor,
            idx,
            hold,
            np.array(features, dtype=str),
            dual,
        )
        space.validate()
        yield space


def prompts(folder):
    shared = pd.read_csv(HERE.parent / "profiles.csv.gz", index_col="gene").mean(axis=1)
    _, genes, _ = untreated(folder)
    names = genes.index.intersection(shared.index).sort_values()
    template = np.sort(shared.loc[names].to_numpy())[::-1]
    out = {}
    for name, _, test in split():
        profile = genes.loc[names].iloc[:, test + 8].mean(axis=1)
        order = profile.sort_values(ascending=False, kind="stable").index
        out[name] = pd.Series(template, index=order).reindex(names)
    df = pd.DataFrame(out).rename_axis("gene")
    assert len(df) > 10000 and df.gt(0).sum().min() >= 1000
    return df


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    out = prompts(args.folder)
    dest = HERE / "profiles.csv.gz"
    if args.write:
        out.to_csv(
            dest, float_format="%.10g", compression={"method": "gzip", "mtime": 0}
        )
    else:
        pd.testing.assert_frame_equal(
            out, pd.read_csv(dest, index_col="gene"), rtol=1e-7, atol=1e-8
        )
    print(out.shape)
    print([space.signature()[:12] for space in spaces(args.folder)])

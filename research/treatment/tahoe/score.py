"""Project only the measured A549 treatment summaries onto frozen lung patterns."""

import argparse
import gzip
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata

from register import DOSES, HERE, files, read, verify, write

RAW = "profiles.csv.gz"
PATTERNS = "../repurpose/contrasts.csv.gz"


def extract(data):
    import pyarrow as pa
    import pyarrow.compute as pc
    import pyarrow.parquet as pq

    genes = pd.read_parquet(data["gene_metadata.parquet"])
    assert genes.gene_symbol.is_unique and len(genes) == 62710
    axis = read(PATTERNS).set_index("gene")
    keep = axis.index.intersection(genes.gene_symbol, sort=False)
    assert axis.index.is_unique and len(keep) == 965
    samples = read("samples.csv").dropna(subset=["genes"]).set_index(list(DOSES))
    assert samples.index.is_unique
    cols = [
        "gene_name",
        "log2FoldChange",
        "plate",
        "drug",
        "concentration",
        "Cell_ID_Cellosaur",
    ]
    parts = []
    for name, path in data.items():
        if not name.startswith("train-"):
            continue
        p = pq.ParquetFile(path)
        selection = pc.SetLookupOptions(pa.array(keep))
        for b in p.iter_batches(batch_size=500000, columns=cols, use_threads=False):
            include = pc.and_(
                pc.equal(b.column("Cell_ID_Cellosaur"), "CVCL_0023"),
                pc.is_in(b.column("gene_name"), options=selection),
            )
            part = b.filter(include).to_pandas()
            parts.append(part)
    long = pd.concat(parts, ignore_index=True)
    assert len(long) == len(samples) * len(keep)
    long.plate = long.plate.astype(int)
    long.drug = long.drug.str.strip()
    long["dose"] = long.concentration.astype(float).round(2)
    gene = long.pivot(index=list(DOSES), columns="gene_name", values="log2FoldChange")
    assert len(gene) == len(samples)
    values = gene.loc[samples.index, keep].astype(float)
    assert np.isfinite(values).sum().sum() > 0
    return values


def raw_bytes(values):
    s = values.to_csv(float_format="%.9g", lineterminator="\n").encode()
    return gzip.compress(s, mtime=0, compresslevel=6)


def score(a, b, spearman=False):
    """Use only paired finite genes and keep the 80% rule on each reference."""
    valid = np.isfinite(b)
    x = a[:, valid]
    y = np.broadcast_to(b[valid], x.shape)
    observed = np.isfinite(x)
    counts = observed.sum(1)
    x = np.where(observed, x, np.nan)
    y = np.where(observed, y, np.nan)
    if spearman:
        # Only the measured genes can contribute to the ranks in a given profile.
        x = rankdata(x, axis=1, nan_policy="omit")
        y = rankdata(y, axis=1, nan_policy="omit")
    a0 = np.where(observed, x - np.nanmean(x, axis=1, keepdims=True), 0.0)
    b0 = np.where(observed, y - np.nanmean(y, axis=1, keepdims=True), 0.0)
    den = np.linalg.norm(a0, axis=1) * np.linalg.norm(b0, axis=1)
    use = (den > 0) & (counts >= 0.8 * valid.sum())
    result = np.divide(-(a0 * b0).sum(1), den, out=np.full(len(a), np.nan), where=use)
    return result, counts


def calculate(v):
    axis = read(PATTERNS).set_index("gene").loc[v.columns]
    assert axis[["direct", "separate"]].notna().all(axis=1).sum() == 887
    summaries = (
        read("samples.csv").dropna(subset=["genes"]).set_index(list(DOSES)).loc[v.index]
    )
    a = v.to_numpy()
    corrected = a.copy()
    for num, t in summaries.groupby(level="plate"):
        mask = summaries.index.get_level_values("plate") == num
        use = mask & summaries.eligible.eq(1).to_numpy()
        assert use.sum() == t.eligible.sum() > 0
        with warnings.catch_warnings():
            warnings.filterwarnings(
                "ignore", "All-NaN slice encountered", category=RuntimeWarning
            )
            center = np.nanmedian(a[use], axis=0)
        corrected[mask] -= center
    out = summaries[["samples", "treated", "control", "eligible"]].astype(int).copy()
    for name in axis:
        ref = axis[name].to_numpy(float)
        response, count = score(a, ref)
        out[name] = response
        out[name + "_genes"] = count
        if name in {"direct", "separate"}:
            out[name + "_rank"] = score(a, ref, True)[0]
            out[name + "_center"] = score(corrected, ref)[0]
    smoking = out[list(axis.columns[2:])]
    assert smoking.shape[1] == 6
    known = smoking.notna().all(axis=1)
    out["smoking_count"] = smoking.gt(0).sum(1).where(known)
    out["smoking_median"] = smoking.median(axis=1, skipna=False)
    return out.reset_index()


def run(data, check):
    verify()
    verify("frozen.sha256")
    if data:
        public = files(data)
        full = extract(public)
        content = raw_bytes(full)
        if check:
            if gzip.decompress((HERE / RAW).read_bytes()) != gzip.decompress(content):
                raise ValueError("Archive mismatch")
        else:
            (HERE / RAW).write_bytes(content)
    compact = read(RAW).set_index(list(DOSES))
    # The source stores single precision. Nine significant figures preserve every value.
    compact = compact.astype(np.float32).astype(float)
    if data:
        np.testing.assert_array_equal(full.to_numpy(), compact.to_numpy())
    x = calculate(compact)
    write(x, "scores.csv", check)
    print(
        len(x),
        "profiles",
        x.direct.notna().sum(),
        "usable directions",
        x.direct_genes.min(),
        x.direct_genes.max(),
        "genes",
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    run(args.data, args.check)

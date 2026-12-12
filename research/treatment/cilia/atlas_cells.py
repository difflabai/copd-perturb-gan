"""Reconstruct GSE136831 epithelial aggregates without loading the full atlas."""

import argparse
import gzip
import hashlib
import io
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from panel import GENES

HASHES = {
    "RawCounts_Sparse.mtx.gz": "266133a964b5c45bf02394acaaff4ea4eb66096ec5a051d92f93dd2747b5850b",
    "metadata.tsv.gz": "147bdd11d720ed30736a459ba62a3d8e2f3f9028a8430e0eb714484f0456049b",
    "AllCells.GeneIDs.txt.gz": "e43b3008945c87a6875d4fb1a99a791fdaefeeb3c5a72a5d17589f621eb83af8",
    "AllCells.cellBarcodes.txt.gz": "0efbb89de618a429e2db0399e25f9b2a0f7cd3b6d6ee9a3da71dfc9318cf1ddc",
    "Adams-smoking-supplement.zip": "bfa2737fd9ef1b54353cab16170c051f97a2bf288b6181f81c36139ed0c23551",
}


def smoke(raw):
    # Same fields as scripts/adams.py. No unreported smoking category is imputed.
    with zipfile.ZipFile(raw / "Adams-smoking-supplement.zip") as z:
        (name,) = [s for s in z.namelist() if s.endswith("file002.xlsx")]
        table = pd.read_excel(io.BytesIO(z.read(name)), header=None)
    history = {}
    for col, labels in [(1, {"S": "yes", "NS": "no"}), (4, {"Yes": "yes", "No": "no"})]:
        for number, s in table.iloc[3:, [col, col + 2]].itertuples(
            index=False, name=None
        ):
            if str(s).strip() in labels:
                history[str(number).strip()] = labels[str(s).strip()]
    return history


def records(raw):
    m = pd.read_csv(raw / "metadata.tsv.gz", sep="\t").set_index("CellBarcode_Identity")
    bars = pd.read_csv(raw / "AllCells.cellBarcodes.txt.gz", header=None)[0]
    assert m.index.is_unique and bars.is_unique and bars.isin(m.index).all()
    m = m.loc[bars]
    keep = m.Subclass_Cell_Identity.isin(
        ["Basal", "Ciliated", "Club"]
    ) & m.Disease_Identity.isin(["COPD", "Control"])
    selected = m.loc[keep]
    counts = (
        selected.groupby(
            ["Subject_Identity", "Disease_Identity", "Subclass_Cell_Identity"]
        )
        .size()
        .unstack(fill_value=0)
        .reset_index()
    )
    counts = counts.rename(
        columns={"Subject_Identity": "donor", "Disease_Identity": "group"}
    )
    assert counts.donor.is_unique
    counts["smoking_history"] = counts.donor.map(smoke(raw)).fillna("unknown")
    counts["primary"] = counts[["Basal", "Ciliated"]].min(1) >= 5
    table = counts.set_index("donor")
    eligible = table[table.primary]
    keys = [
        f"{d}_{cell}"
        for d, row in eligible.iterrows()
        for cell in ["Basal", "Ciliated", "Club"]
        if row[cell] > 0
    ]
    ids = pd.Categorical(
        m.Subject_Identity + "_" + m.Subclass_Cell_Identity, categories=keys
    ).codes.copy()
    ids[~keep] = -1
    for i, k in enumerate(keys):
        d, c = k.split("_")
        assert (ids == i).sum() == table.loc[d, c]
    return counts, keys, ids


def collect(raw, folder):
    for name, sha in HASHES.items():
        with (raw / name).open("rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == sha, name
    counts, keys, ids = records(raw)
    print(counts.groupby(["group", "primary", "smoking_history"]).size(), flush=True)
    names = pd.read_csv(
        raw / "AllCells.GeneIDs.txt.gz", sep="\t"
    ).HGNC_EnsemblAlt_GeneID
    sums = np.zeros((len(names), len(keys)), dtype=np.int64)
    gene_id = pd.Categorical(names, categories=GENES).codes
    target_cells = np.zeros((len(GENES), len(ids)), dtype=np.int64)
    with gzip.open(raw / "RawCounts_Sparse.mtx.gz", "rb") as f:
        assert f.readline().startswith(b"%%MatrixMarket")
        ng, nc, expected = map(int, f.readline().split())
        assert len(ids) == nc and ng == len(names)
        n = 0
        for chunk in pd.read_csv(
            f, sep=" ", header=None, dtype=np.int32, chunksize=3000000
        ):
            i, j, c = chunk.to_numpy().T
            k = ids[j - 1]
            use = k >= 0
            np.add.at(sums, (i[use] - 1, k[use]), c[use])
            on_panel = gene_id[i[use] - 1]
            specified = on_panel >= 0
            np.add.at(
                target_cells,
                (on_panel[specified], j[use][specified] - 1),
                c[use][specified],
            )
            n += len(i)
            if n % 120000000 == 0:
                print(n, flush=True)
    assert n == expected and (sums.sum(0) > 0).all()
    by_gene = pd.DataFrame(sums, index=names, columns=keys).groupby(level=0).sum()
    positive = {}
    for k, key in enumerate(keys):
        sub = target_cells[:, ids == k]
        np.testing.assert_array_equal(
            sub.sum(1), by_gene.reindex(GENES, fill_value=0)[key]
        )
        positive[key] = (sub > 0).sum(1)
    pd.DataFrame(positive, index=GENES).rename_axis("gene").to_csv(
        folder / "atlas_positive.csv"
    )
    x = np.log1p(by_gene * 10000 / sums.sum(axis=0)).rename_axis("gene")
    by_gene.rename_axis("gene").to_csv(folder / "atlas_counts.csv.gz")
    pd.Series(sums.sum(0), index=keys, name="total").rename_axis("group").to_csv(
        folder / "atlas_depths.csv"
    )
    counts.to_csv(folder / "atlas_subjects.csv", index=False)
    x.to_csv(folder / "atlas_scores.csv.gz", float_format="%.12g")
    print("Saved", x.shape, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("raw", type=Path)
    p.add_argument("folder", type=Path)
    a = p.parse_args()
    collect(a.raw, a.folder)

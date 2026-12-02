"""Read raw counts and donor annotations from the published Emphysema Cell Atlas."""

from pathlib import Path

import h5py
import numpy as np
import pandas as pd
from scipy import sparse

RAW = Path("data/raw")
PROCESSED = Path("data/processed")


def column(h5, key):
    data = h5[key]
    if isinstance(data, h5py.Dataset):
        return data.asstr()[:]
    codes = data["codes"][:]
    if (codes < 0).any():
        raise ValueError(f"Missing value in {key}")
    return data["categories"].asstr()[:][codes]


def main():
    with h5py.File(RAW / "atlas-at2.h5ad") as f:
        g = f["raw/X"]
        counts = sparse.csr_matrix(
            (g["data"][:], g["indices"][:], g["indptr"][:]),
            shape=tuple(g.attrs["shape"]),
        )
        if not np.all(counts.data == np.floor(counts.data)) or counts.min() < 0:
            raise ValueError("Expected raw nonnegative counts")
        donor = column(f, "obs/donor_id")
        status = column(f, "obs/disease")
        coding = column(f, "raw/var/feature_type") == "protein_coding"
        genes = column(f, "raw/var/feature_name")[coding]
        counts = counts[:, coding]
    rows = {}
    labels = []
    for key in sorted(set(donor)):
        (group,) = np.unique(status[donor == key])
        rows[key] = np.asarray(counts[donor == key].sum(axis=0)).ravel()
        labels.append((key, group, (donor == key).sum()))
    by_gene = pd.DataFrame(rows, index=genes).groupby(level=0).sum()
    norm = np.log1p(by_gene.div(by_gene.sum(axis=0), axis=1) * 10000)
    PROCESSED.mkdir(parents=True, exist_ok=True)
    norm.to_csv(PROCESSED / "atlas_logcp10k.tsv.gz", sep="\t", index_label="gene")
    pd.DataFrame(labels, columns=["donor", "disease", "cells"]).to_csv(
        "results/atlas_donors.csv", index=False
    )


if __name__ == "__main__":
    main()

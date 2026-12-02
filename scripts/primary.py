"""Prepare donor-level and cell-level AT2 inputs using the GEO smoking phenotypes."""

import csv
import gzip

import h5py
import numpy as np
import pandas as pd
from atlas import PROCESSED, RAW, column
from scipy import sparse


def geo_header(path):
    fields = []
    with gzip.open(path, "rt") as f:
        for row in csv.reader(f, delimiter="\t"):
            if row and row[0] == "!series_matrix_table_begin":
                break
            if row and row[0].startswith("!Sample_"):
                fields.append(row)
    return fields


def main():
    meta = geo_header(RAW / "GSE173896_series_matrix.txt.gz")
    donors = next(r[1:] for r in meta if r[0] == "!Sample_title")
    accession = next(r[1:] for r in meta if r[0] == "!Sample_geo_accession")
    annotations = [r[1:] for r in meta if r[0] == "!Sample_characteristics_ch1"]
    rows = []
    for i, donor in enumerate(donors):
        text = " ".join(r[i].lower() for r in annotations)
        if "non-copd smokers" in text:
            group = "smoking control"
        elif "never smokers" in text:
            group = "never smoker"
        elif "copd patients" in text:
            group = "COPD"
        else:
            raise ValueError(donor)
        rows.append((donor, accession[i], group))
    donor_table = pd.DataFrame(rows, columns=["donor", "gsm", "group"]).set_index(
        "donor"
    )
    with h5py.File(RAW / "exposed-at2.h5ad") as f:
        cells = pd.DataFrame(
            {
                k: column(f, "obs/" + k)
                for k in (
                    "donor_id",
                    "disease",
                    "sex",
                    "development_stage",
                    "cell_type",
                )
            }
        )
        cells = cells.loc[cells.cell_type == "pulmonary alveolar type 2 cell"].copy()
        donor_table["cells"] = cells.donor_id.value_counts()
        donor_table["included"] = (donor_table.cells >= 20) & (
            donor_table.group != "never smoker"
        )
        donor_table = donor_table.join(
            cells.drop_duplicates("donor_id").set_index("donor_id")[
                ["sex", "development_stage"]
            ]
        )
        donor_table["sample_wave"] = np.where(
            donor_table.gsm.str.startswith("GSM528"), "original", "added"
        )
        cells = cells[cells.donor_id.isin(donor_table.index[donor_table.included])]
        assert (
            cells.disease.str.contains("obstructive").to_numpy()
            == cells.donor_id.map(donor_table.group).eq("COPD").to_numpy()
        ).all()
        g = f["raw/X"]
        full = sparse.csr_matrix(
            (g["data"][:], g["indices"][:], g["indptr"][:]),
            shape=tuple(g.attrs["shape"]),
        )
        counts = full[cells.index.to_numpy()]
        del full
        if np.any(counts.data != np.floor(counts.data)) or np.any(counts.data < 0):
            raise ValueError("Raw count check failed")
        coding = column(f, "raw/var/feature_type") == "protein_coding"
        symbols = column(f, "raw/var/feature_name")[coding]
        genes, gene_index = np.unique(symbols, return_inverse=True)
        merge = sparse.csr_matrix(
            (np.ones(len(symbols), np.float32), (np.arange(len(symbols)), gene_index)),
            shape=(len(symbols), len(genes)),
        )
        counts = (counts[:, coding] @ merge).tocsr()
    PROCESSED.mkdir(exist_ok=True, parents=True)
    cells[["donor_id"]].to_csv(PROCESSED / "cell_donors.csv", index=False)
    pd.Series(genes, name="gene").to_csv(PROCESSED / "genes.csv", index=False)
    donor_table.to_csv("results/cohort.csv")
    sparse.save_npz(PROCESSED / "cells.npz", counts)
    by_donor = pd.DataFrame(
        {
            d: np.asarray(counts[cells.donor_id.values == d].sum(axis=0)).ravel()
            for d in donor_table.index[donor_table.included]
        },
        index=genes,
    )
    norm = np.log1p(10000 * by_donor.div(by_donor.sum(axis=0), axis=1))
    norm.to_csv(PROCESSED / "primary_logcp10k.tsv.gz", sep="\t", index_label="gene")


if __name__ == "__main__":
    main()

"""Prepare the GSE171541 AT2 transfer cohort from author labels and UMI counts."""

import ast
import gzip
import json
from pathlib import Path

import numpy as np
import pandas as pd
from atlas import PROCESSED, RAW
from primary import geo_header
from scipy import sparse


def label_maps():
    # Read only the three codebook literals from the manufacturer's public text file.
    body = ast.parse((RAW / "rhapsody_cell_label.py.txt").read_text()).body
    keys = {}
    for item in body:
        if not isinstance(item, ast.Assign) or not isinstance(
            item.targets[0], ast.Name
        ):
            continue
        name = item.targets[0].id
        if name in ("A96_cell_key1", "A96_cell_key2", "A96_cell_key3"):
            values = ast.literal_eval(item.value)
            assert len(values) == len(set(values)) == 96
            keys[name] = {value: i for i, value in enumerate(values)}
    return [keys[f"A96_cell_key{i}"] for i in (1, 2, 3)]


def decode(header, maps):
    identifiers = []
    for col in header:
        donor, sequence, *_ = col.split("_")
        digits = [
            key.get(block) for key, block in zip(maps, sequence.split("."), strict=True)
        ]
        if None in digits:
            identifiers.append(None)
        else:
            first, second, third = digits
            # The GEO authors used the original 96^3 bead index.
            identifiers.append(f"{donor}_{1 + first * 96**2 + second * 96 + third}")
    return pd.Index(identifiers)


def cohort():
    header = geo_header(RAW / "GSE171541_series_matrix.txt.gz")
    names = next(r[1:] for r in header if r[0] == "!Sample_title")
    tags = [r[1:] for r in header if r[0] == "!Sample_characteristics_ch1"]
    frame = pd.DataFrame(
        {r[0].split(": ")[0]: [v.split(": ", 1)[1] for v in r] for r in tags}
    )
    frame["gsm"] = next(r[1:] for r in header if r[0] == "!Sample_geo_accession")
    donor = [n.replace("COPD", "copd.o").replace("_", ".") for n in names]
    frame.index = pd.Index(donor, name="donor")
    frame["age"] = pd.to_numeric(frame.age)
    return frame


def main():
    Path("results/conditional").mkdir(parents=True, exist_ok=True)
    matrix = RAW / "GSE171541_UMI_count.txt.gz"
    labels = pd.read_csv(
        RAW / "GSE171541_CellType_Metadata.txt.gz", sep="\t"
    ).set_index("cell_id")
    with gzip.open(matrix, "rt") as f:
        genes_col, *columns = f.readline().rstrip().split("\t")
    assert genes_col == "gene" and labels.index.is_unique
    all_ids = decode(columns, label_maps())
    known = all_ids.dropna()
    assert (
        known.is_unique
        and known.isin(labels.index).all()
        and len(known) > 0.98 * len(labels)
    )
    assert len(columns) == len(labels)
    lookup = labels.reindex(all_ids)
    donors = np.array([col.split("_", 1)[0] for col in columns])
    at2 = lookup.cell_type.eq("alveolar type 2 cells").to_numpy()
    meta = cohort()
    assert set(meta.index) == set(donors)
    meta["mapped_at2"] = pd.Series(donors[at2]).value_counts()
    meta["included"] = (
        (meta.group == "smoker") & (meta.age >= 40) & (meta.mapped_at2 >= 20)
    )
    idx = np.flatnonzero(at2 & np.isin(donors, meta.index[meta.included]))
    assert set(meta[meta.included].disease) == {"COPD", "healthy"}
    coding = set(pd.read_csv(PROCESSED / "genes.csv").gene)
    genes = []
    rows = []
    with gzip.open(matrix, "rb") as f:
        next(f)
        for line in f:
            gene, values = line.split(b"\t", 1)
            name = gene.decode()
            if name not in coding:
                continue
            row = np.fromstring(values, dtype=np.int32, sep="\t")
            assert len(row) == len(columns) and row.min() >= 0
            genes.append(name)
            rows.append(sparse.csr_matrix(row[idx][None, :]))
    symbols, code = np.unique(genes, return_inverse=True)
    merge = sparse.csr_matrix(
        (np.ones(len(code), np.float32), (np.arange(len(code)), code)),
        shape=(len(code), len(symbols)),
    )
    cells = (sparse.vstack(rows, format="csr").T @ merge).tocsr()
    assert (np.asarray(cells.sum(axis=1)).ravel() > 0).all()
    sparse.save_npz(PROCESSED / "GSE171541_cells.npz", cells)
    pd.Series(symbols, name="gene").to_csv(
        PROCESSED / "GSE171541_genes.csv", index=False
    )
    pd.DataFrame(
        {
            "donor": donors[idx],
            "copd": meta.disease.loc[donors[idx]].eq("COPD").to_numpy(),
        }
    ).to_csv(PROCESSED / "GSE171541_cell_donors.csv", index=False)
    meta.to_csv("results/conditional/GSE171541_donors.csv")
    info = {
        "labeled_cells": len(labels),
        "unique_exact_joins": len(known),
        "unmapped_excluded": int(all_ids.isna().sum()),
        "eligible_cells": len(idx),
        "eligible_donors": int(meta.included.sum()),
        "coding_genes_measured": len(symbols),
    }
    Path("results/conditional/GSE171541_join.json").write_text(
        json.dumps(info, indent=2) + "\n"
    )
    print(info)


if __name__ == "__main__":
    main()

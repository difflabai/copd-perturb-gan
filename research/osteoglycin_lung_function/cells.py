"""Recover OGN counts and capture fractions per fibroblast donor in two public atlases."""

import argparse
import gzip
import io
import json
import sys
import zipfile
from pathlib import Path

import h5py
import numpy as np
import pandas as pd
from inputs import HERE, digest, save_csv
from scipy import sparse

REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "scripts"))
from atlas import column
from primary import geo_header


def verify(raw, names):
    sources = {
        s["file"]: s for s in json.loads((REPO / "data/sources.json").read_text())
    }
    for name in names:
        if digest(raw / name) != sources[name]["sha256"]:
            raise ValueError(f"Source hash mismatch for {name}")


def subject_info(path):
    rows = geo_header(path)
    titles = next(r[1:] for r in rows if r[0] == "!Sample_title")
    codes = next(r[1:] for r in rows if r[0] == "!Sample_geo_accession")
    chars = [r[1:] for r in rows if r[0] == "!Sample_characteristics_ch1"]
    return [
        (title, gsm, " ".join(terms).lower())
        for title, gsm, terms in zip(titles, codes, zip(*chars))
    ]


def small(raw):
    verify(raw, ["exposed-at2.h5ad", "GSE173896_series_matrix.txt.gz"])
    info = subject_info(raw / "GSE173896_series_matrix.txt.gz")
    with h5py.File(raw / "exposed-at2.h5ad") as f:
        donor = column(f, "obs/donor_id")
        mask = column(f, "obs/author_cell_type") == "Fibroblast"
        keep = np.flatnonzero(mask)
        group = f["raw/X"]
        matrix = sparse.csr_matrix(
            (group["data"][:], group["indices"][:], group["indptr"][:]),
            shape=group.attrs["shape"],
        )[keep]
        gene = column(f, "raw/var/feature_name") == "OGN"
        assert (
            gene.sum() == 1
            and np.min(matrix.data) >= 0
            and np.all(matrix.data == np.floor(matrix.data))
        )
        counts = np.asarray(matrix[:, gene].sum(axis=1)).ravel()
        library = np.asarray(matrix.sum(axis=1)).ravel()
    rows = []
    assert set(donor) == {r[0] for r in info}
    for subject, gsm, terms in info:
        if "non-copd smokers" in terms:
            disease, smoke = "Control", "yes"
        elif "never smokers" in terms:
            disease, smoke = "Control", "no"
        elif "copd patients" in terms:
            disease, smoke = "COPD", "unreported in series matrix"
        else:
            raise ValueError(terms)
        sel = donor[keep] == subject
        rows.append(
            (
                subject,
                disease,
                smoke,
                np.nan,
                np.sum(donor == subject),
                sel.sum(),
                int(counts[sel].sum()),
                int(library[sel].sum()),
                "original" if gsm.startswith("GSM528") else "added",
            )
        )
    return rows


def large(raw):
    names = [
        "Adams-smoking-supplement.zip",
        "GSE136831_series_matrix.txt.gz",
        "metadata.tsv.gz",
        "AllCells.cellBarcodes.txt.gz",
        "AllCells.GeneIDs.txt.gz",
        "RawCounts_Sparse.mtx.gz",
    ]
    verify(raw, names)
    with zipfile.ZipFile(raw / names[0]) as archive:
        (name,) = [s for s in archive.namelist() if s.endswith("file002.xlsx")]
        table = pd.read_excel(io.BytesIO(archive.read(name)), header=None)
    smoke = {}
    for col, labels in [(1, {"S": "yes", "NS": "no"}), (4, {"Yes": "yes", "No": "no"})]:
        for d, s in table.iloc[3:, [col, col + 2]].itertuples(index=False, name=None):
            if str(s).strip() in labels:
                smoke[str(d).strip()] = labels[str(s).strip()]
    header = geo_header(raw / names[1])
    subjects = next(r[1:] for r in header if r[0] == "!Sample_title")
    ages = next(
        r[1:]
        for r in header
        if r[0] == "!Sample_characteristics_ch1" and r[1].startswith("age:")
    )
    age = {s.split()[0]: int(a.split()[-1]) for s, a in zip(subjects, ages)}
    meta = pd.read_csv(raw / names[2], sep="\t").set_index("CellBarcode_Identity")
    barcodes = pd.read_csv(raw / names[3], header=None)[0]
    assert meta.index.is_unique and barcodes.is_unique
    meta = meta.loc[barcodes]
    eligible = meta.Disease_Identity.isin(["Control", "COPD"])
    donor_keys = sorted(meta.loc[eligible, "Subject_Identity"].unique())
    cell_codes = (
        pd.Categorical(meta.Subject_Identity, categories=donor_keys).codes.astype(int)
        + 1
    )
    n_cells = np.bincount(cell_codes, minlength=len(donor_keys) + 1)
    cell_codes[~meta.Manuscript_Identity.eq("Fibroblast").to_numpy()] = 0
    n_fib = np.bincount(cell_codes, minlength=len(n_cells))
    genes = pd.read_csv(raw / names[4], sep="\t")
    ix = np.flatnonzero(genes.HGNC_EnsemblAlt_GeneID == "OGN") + 1
    assert len(ix) == 1
    total = np.zeros_like(n_cells)
    counts = np.zeros_like(n_cells)
    with gzip.open(raw / names[5], "rb") as f:
        assert f.readline().startswith(b"%%MatrixMarket")
        ng, nc, expected = map(int, f.readline().split())
        assert len(genes) == ng and len(meta) == nc
        seen = 0
        for chunk in pd.read_csv(
            f, sep=" ", header=None, dtype=np.int32, chunksize=3000000
        ):
            i, j, v = chunk.to_numpy().T
            g = cell_codes[j - 1]
            total += np.bincount(g, weights=v, minlength=len(total)).astype(np.int64)
            targeted = i == ix[0]
            counts += np.bincount(
                g[targeted], weights=v[targeted], minlength=len(total)
            ).astype(np.int64)
            seen += len(v)
        assert seen == expected
    label = (
        meta.drop_duplicates("Subject_Identity")
        .set_index("Subject_Identity")
        .Disease_Identity
    )
    return [
        (
            d,
            label[d],
            smoke.get(d, "unknown"),
            age[d],
            n_cells[k],
            n_fib[k],
            counts[k],
            total[k],
            "",
        )
        for k, d in enumerate(donor_keys, 1)
    ]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cohort", choices=["GSE136831", "GSE173896"])
    p.add_argument("raw", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    rows = (large if a.cohort == "GSE136831" else small)(a.raw)
    df = pd.DataFrame(
        rows,
        columns=[
            "donor",
            "disease",
            "smoking_history",
            "age",
            "all_cells",
            "fibroblasts",
            "ogn_umi",
            "total_umi",
            "wave",
        ],
    )
    df["ogn_per_10k"] = 10000 * df.ogn_umi / df.total_umi.replace(0, np.nan)
    df["captured_fibroblast_percent"] = 100 * df.fibroblasts / df.all_cells
    save_csv(df, f"{a.cohort}_fibroblasts.csv", a.write)

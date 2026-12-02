"""Stream GSE136831 triplets into ATII pseudobulks without materializing the full atlas."""

import gzip
import io
import zipfile

import numpy as np
import pandas as pd
from atlas import PROCESSED, RAW
from primary import geo_header


def main():
    with zipfile.ZipFile(RAW / "Adams-smoking-supplement.zip") as z:
        (name,) = [s for s in z.namelist() if s.endswith("file002.xlsx")]
        table = pd.read_excel(io.BytesIO(z.read(name)), header=None)
    history = {}
    for col, labels in [(1, {"S": "yes", "NS": "no"}), (4, {"Yes": "yes", "No": "no"})]:
        for donor, smoking in table.iloc[3:, [col, col + 2]].itertuples(
            index=False, name=None
        ):
            smoking = str(smoking).strip()
            if smoking in labels:
                history[str(donor).strip()] = labels[smoking]
    meta = geo_header(RAW / "GSE136831_series_matrix.txt.gz")
    subjects = next(r[1:] for r in meta if r[0] == "!Sample_title")
    ages = next(
        r[1:]
        for r in meta
        if r[0] == "!Sample_characteristics_ch1" and r[1].startswith("age:")
    )
    age = {key.split()[0]: int(v.split()[-1]) for key, v in zip(subjects, ages)}
    cells = pd.read_csv(RAW / "metadata.tsv.gz", sep="\t").set_index(
        "CellBarcode_Identity"
    )
    barcodes = pd.read_csv(RAW / "AllCells.cellBarcodes.txt.gz", header=None)[0]
    assert (
        cells.index.is_unique
        and barcodes.is_unique
        and barcodes.isin(cells.index).all()
    )
    cells = cells.loc[barcodes]
    mask = cells.Manuscript_Identity.eq("ATII") & cells.Disease_Identity.isin(
        ["COPD", "Control"]
    )
    selected = cells.loc[mask]
    donor = (
        selected.groupby(["Subject_Identity", "Disease_Identity"])
        .size()
        .rename("cells")
        .reset_index()
    )
    donor = donor.rename(
        columns={"Subject_Identity": "donor", "Disease_Identity": "group"}
    ).set_index("donor")
    donor["age"] = donor.index.map(age)
    donor["smoking_history"] = pd.Series(history)
    donor["included"] = (donor.cells >= 20) & (
        ((donor.group == "COPD") & (donor.smoking_history == "yes"))
        | ((donor.group == "Control") & (donor.age >= 40))
    )
    donor.to_csv("results/adams_donors.csv")
    eligible = donor[donor.included]
    if set(eligible.group) != {"COPD", "Control"}:
        raise ValueError("Both groups must contain eligible donors")
    keys = eligible.index
    groups = pd.Categorical(cells.Subject_Identity, categories=keys).codes.copy()
    groups[~mask] = -1
    genes = pd.read_csv(RAW / "AllCells.GeneIDs.txt.gz", sep="\t")
    sums = np.zeros((len(genes), len(keys)), dtype=np.int64)
    with gzip.open(RAW / "RawCounts_Sparse.mtx.gz", "rb") as f:
        assert f.readline().startswith(b"%%MatrixMarket")
        ng, nc, expected = map(int, f.readline().split())
        assert ng == len(genes) and nc == len(cells)
        seen = 0
        for chunk in pd.read_csv(
            f, sep=" ", header=None, dtype=np.int32, chunksize=3000000
        ):
            i, j, v = chunk.to_numpy().T
            ids = groups[j - 1]
            include = ids >= 0
            np.add.at(sums, (i[include] - 1, ids[include]), v[include])
            seen += len(v)
        assert seen == expected
    counts = (
        pd.DataFrame(sums, index=genes["HGNC_EnsemblAlt_GeneID"], columns=keys)
        .groupby(level=0)
        .sum()
    )
    coding = pd.read_csv(PROCESSED / "genes.csv").gene
    counts = counts.loc[counts.index.intersection(coding)]
    np.log1p(counts.div(counts.sum(), axis=1) * 10000).to_csv(
        PROCESSED / "adams_logcp10k.tsv.gz", sep="\t", index_label="gene"
    )


if __name__ == "__main__":
    main()

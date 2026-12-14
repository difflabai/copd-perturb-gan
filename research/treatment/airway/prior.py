"""Structure-only rankings using the earlier PCL worksheet and the published growth confirmations."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd
from rdkit import Chem, DataStructs
from rdkit.Chem import rdFingerprintGenerator
from scipy.linalg import solve

HERE = Path(__file__).resolve().parent
WORKBOOK = "5af0b1a07ccc12df5507c071bb1b0b1ee1c8106402d749ba28ff14336136afad"
GEN = rdFingerprintGenerator.GetMorganGenerator(
    radius=2, fpSize=2048, includeChirality=True
)
REFERENCE = {"abacavir", "leflunomide", "luteolin"}


def checked_sheet(file, name):
    if hashlib.sha256(file.read_bytes()).hexdigest() != WORKBOOK:
        raise ValueError("Wrong supplemental workbook")
    book = openpyxl.load_workbook(file, read_only=True, data_only=True)
    try:
        sheet = book[name]
        rows = list(sheet.iter_rows(values_only=True))
    finally:
        book.close()
    assert rows[0] == ("Library", "Name", "Donor", "Concentration (µM)", "Mean Z Score")
    return pd.DataFrame(rows[1:], columns=["library", "entry", "donor", "um", "z"])


def training(file):
    records = checked_sheet(file, "PCL")
    records["z"] = pd.to_numeric(records.z, errors="raise")
    assert len(records) == 2554 and records.um.eq(5).all()
    donor = records.pivot(index="entry", columns="donor", values="z")[[1.0, "2a"]]
    assert np.isfinite(donor).all().all()
    donor.columns = ["score_1", "score_2a"]
    df = pd.read_csv(HERE / "reference.csv").merge(
        donor, how="left", on="entry", validate="one_to_one"
    )
    assert (
        len(df) == 692 and df.inchikey.str[:14].is_unique and not df.isna().any().any()
    )
    keys = df.smiles.map(lambda x: Chem.MolToInchiKey(Chem.MolFromSmiles(x)))
    valid = df.inchikey.eq(keys)
    # Same connectivity but conflicting stereochemical records for this one reference.
    assert df.loc[~valid, "entry"].to_list() == ["Cefotetan"]
    return df.loc[valid].copy()


def fp(smiles, keys):
    mols = [Chem.MolFromSmiles(s) for s in smiles]
    assert all(Chem.MolToInchiKey(m) == k for m, k in zip(mols, keys, strict=True))
    return [GEN.GetFingerprint(m) for m in mols]


def matrix(query, ref):
    return np.asarray([DataStructs.BulkTanimotoSimilarity(q, ref) for q in query])


def estimate(path):
    df = training(path)
    q = pd.read_csv(HERE / "registry.csv").query("status=='eligible'").copy()
    assert len(q) == 115 and q.inchikey.str[:14].is_unique
    assert set(q.inchikey.str[:14]).isdisjoint(df.inchikey.str[:14])
    keep = pd.DataFrame(json.loads((HERE.parent / "growth" / "panel.json").read_text()))
    keep = keep[keep.name.isin(REFERENCE)].reset_index(drop=True)
    assert len(keep) == 3 and set(keep.name) == REFERENCE
    anchors = fp(keep.smiles, keep.inchikey)
    tr = fp(df.smiles, df.inchikey)
    test = fp(q.smiles, q.inchikey)
    k = matrix(tr, tr)
    y = df[["score_1", "score_2a"]].mean(axis=1).to_numpy()
    alpha = solve(k + np.eye(len(k)), y - y.mean(), assume_a="pos")
    cross = matrix(test, tr)
    positives = matrix(test, anchors)
    q["prior_growth"] = positives.max(axis=1)
    q["closest_growth"] = keep.name.to_numpy()[positives.argmax(axis=1)]
    q["ridge"] = cross @ alpha + y.mean()
    q["nearest_reference_similarity"] = cross.max(axis=1)
    q["nearest_reference"] = df.entry.to_numpy()[cross.argmax(axis=1)]
    return q[
        [
            "name",
            "prior_growth",
            "closest_growth",
            "ridge",
            "nearest_reference_similarity",
            "nearest_reference",
        ]
    ].reset_index(drop=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    table = estimate(args.workbook)
    path = HERE / "prior.csv"
    if args.write:
        table.to_csv(path, index=False, float_format="%.12g")
    else:
        pd.testing.assert_frame_equal(table, pd.read_csv(path), rtol=1e-8, atol=1e-9)
    for rule in ["prior_growth", "ridge"]:
        print(rule, table.nlargest(5, rule).name.to_list())

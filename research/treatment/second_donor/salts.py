"""Distinguish multiple copies of one active structure from a mixture.
Tables are a sensitivity check. Do not change the registered inputs.
"""

import argparse
import sys

import pandas as pd
from rdkit import Chem, RDLogger
from rdkit.Chem.MolStandardize import rdMolStandardize

from source import ROOT, emit, read

sys.path.insert(0, str(ROOT / "original_screens"))
from match import COUNTERIONS


def fragment(m):
    parts = Chem.GetMolFrags(m, asMols=True)
    if len(parts) == 1:
        return Chem.MolToInchiKey(m), 1
    keep = [p for p in parts if Chem.MolToSmiles(p) not in COUNTERIONS]
    active = [
        Chem.MolToInchiKey(rdMolStandardize.Uncharger().uncharge(p)) for p in keep
    ]
    if not keep or len(set(active)) != 1 or "" in active:
        return "", 0
    return active[0], len(keep)


def repeated(check=False):
    RDLogger.DisableLog("rdApp.*")
    t = read("pubchem.csv.gz", dtype={"cid": str})
    link = read("identity.csv").set_index("name")
    data = []
    for name, g in t.groupby("name"):
        if (
            not link.at[name, "dictionary"]
            or link.at[name, "reason"] != "ambiguous PubChem"
        ):
            continue
        parents = []
        for row in g.itertuples():
            if not row.smiles:
                continue
            mol = Chem.MolFromSmiles(row.smiles)
            if not mol or Chem.MolToInchiKey(mol) != row.inchi:
                parents.append(("", 0))
            else:
                parents.append(fragment(mol))
        if not parents or len(set(parents)) != 1:
            continue
        key, n = parents[0]
        if n > 1 and key == link.at[name, "dictionary"]:
            data.append(
                {
                    "entry": name,
                    "key": key,
                    "copies": n,
                    "cids": "|".join(g.cid),
                    "if_parent_um": 5,
                    "if_formula_unit_um": 5 * n,
                }
            )
    x = pd.DataFrame(data)
    emit("multiple.csv", x, check)
    print(len(x), x.entry.tolist()[:6])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    repeated(p.parse_args().check)

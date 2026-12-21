"""Keep identical molecules and exposure prompts in the COPD and bone tests."""

import argparse
import json
import os
import sqlite3
from pathlib import Path

import pandas as pd
from rdkit import Chem
from rdkit.Chem import Descriptors
from rdkit.Chem.EnumerateStereoisomers import EnumerateStereoisomers

from iteration_scope import local_imports, require_local

with local_imports():
    import active_release as active
    import everyday_screen as e
    from context_data import publish
    from everyday_screen import HERE, D, cd, read, stamp
require_local(active, e, cd)
P = HERE / "inhaler_bone"
PLAN = HERE / "INHALER_BONE_PLAN.md"
PANEL = P / "panel.csv"
MOL = P / "molecules.csv"
SET = P / "inputs.json"
BD = "CHEMBL1370"
FP = "CHEMBL1473"
FF = "CHEMBL1676"
IDS = {BD: "budesonide", FP: "fluticasone propionate", FF: "fluticasone furoate"}
KEYS = {
    BD: "VOVIALXJUBGFJZ-KWVAZRHASA-N",
    FP: "WMWTYOKRWGGJOA-CENSZEJFSA-N",
    FF: "XTULMSXFIHGYFS-VLSRWLAYSA-N",
}
N = 20


def refresh_data():
    uri = Path(os.environ["CHDC"]).resolve().as_uri() + "?mode=ro&immutable=1"
    with sqlite3.connect(uri, uri=True) as c:
        return pd.read_sql_query(
            """select chembl_id as key,pref_name as name,standard_inchi_key as inchikey,canonical_smiles as smiles from molecule_dictionary join compound_structures using(molregno) where chembl_id in (?,?,?) order by chembl_id""",
            c,
            params=list(IDS),
        )


def variants(r):
    mol = Chem.MolFromSmiles(r.smiles)
    if not mol or Chem.MolToInchiKey(mol) != r.inchikey or IDS[r.key] != r.name.lower():
        raise ValueError("Changed chemistry")
    yield "main", mol
    forms = list(EnumerateStereoisomers(mol))
    if len(forms) != (2 if r.key == BD else 1):
        raise ValueError("Changed stereo")
    if r.key == BD:
        (idx,) = [
            i
            for i, v in Chem.FindMolChiralCenters(
                mol, includeUnassigned=True, useLegacyImplementation=False
            )
            if v == "?"
        ]
        for m in forms:
            sign = dict(Chem.FindMolChiralCenters(m, useLegacyImplementation=False))[
                idx
            ]
            yield "22" + sign, m


def panel(t):
    if not t.key.is_unique or t.set_index("key").inchikey.to_dict() != KEYS:
        raise ValueError("Changed structure")
    rows = []
    for r in t.itertuples():
        for form, mol in variants(r):
            ik = Chem.MolToInchiKey(mol)
            smiles = Chem.MolToSmiles(mol, isomericSmiles=True)
            if Chem.MolToInchiKey(Chem.MolFromSmiles(smiles)) != ik:
                raise ValueError("Round trip changed")
            for nm in [1000, 1]:
                for label in ["named", "neutral"]:
                    name = IDS[r.key] if label == "named" else "compound"
                    key = (
                        r.key
                        if (form, nm, label) == ("main", 1000, "named")
                        else f"{r.key}_{form}_{nm}_{label}"
                    )
                    rows.append(
                        {
                            "key": key,
                            "name": name,
                            "smiles": smiles,
                            "um": nm / 1000,
                            "inchikey": ik,
                            "weight": Descriptors.MolWt(mol),
                            "molecule": r.key,
                            "drug": IDS[r.key],
                            "form": form,
                            "nm": nm,
                            "label": label,
                        }
                    )
    v = pd.DataFrame(rows)
    if (
        len(v) != N
        or v.inchikey.nunique() != 5
        or not v.key.is_unique
        or v.duplicated(["name", "smiles", "um"]).any()
        or set(v.form) != {"main", "22S", "22R"}
    ):
        raise ValueError("Missing prompt")
    return v


def inputs():
    return {
        "source": "ChEMBL 37",
        "hashes": {
            str(f.relative_to(HERE)): stamp(f)
            for f in [
                PANEL,
                MOL,
                PLAN,
                HERE / "inhaler_bone_panel.py",
                HERE / "active_models.csv",
                HERE / "active_release.py",
            ]
        },
        "version": active.RELEASE,
        "wheel": active.WHEEL_SHA256,
    }


def frozen():
    active.configuration()
    if json.loads(SET.read_text()) != inputs():
        raise ValueError("Panel changed")
    publish(PANEL, panel(read(MOL)), True)
    return read(PANEL)


def run(check, refresh):
    if refresh:
        publish(MOL, refresh_data(), check)
    publish(PANEL, panel(read(MOL)), check)
    publish(SET, inputs(), check)
    print(D, len(frozen()), stamp(PANEL))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--refresh", action="store_true")
    cli.add_argument("--check", action="store_true")
    run(**vars(cli.parse_args()))

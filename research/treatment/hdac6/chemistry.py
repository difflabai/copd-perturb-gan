"""Prepare a date split. Do not use numerical results for the later or named molecules."""

import argparse
import hashlib
import json
from functools import cache
from pathlib import Path
from urllib.parse import quote

import numpy as np
import pandas as pd
from rdkit import Chem, rdBase
from rdkit.Chem import Descriptors
from rdkit.Chem.MolStandardize import rdMolStandardize as standard
from rdkit.Chem.Scaffolds.MurckoScaffold import MurckoScaffoldSmiles

from download import BASE, TARGETS, client

HERE = Path(__file__).resolve().parent
NAMES = [
    "ACY-1083",
    "KA2507",
    "Ricolinostat",
    "Citarinostat",
    "Vorinostat",
    "Tubastatin A",
    "CAY10603",
    "Nexturastat A",
    "LMK-235",
    "T-518",
    "CHEMBL3415627",
]
DATE = 2020
UNCHARGE = standard.Uncharger()


@cache
def identity(smiles):
    if not smiles:
        return None, None
    with rdBase.BlockLogs():
        m = Chem.MolFromSmiles(smiles)
        if not m:
            return None, None
        try:
            m = UNCHARGE.uncharge(standard.FragmentParent(m))
            Chem.SanitizeMol(m)
            key = Chem.MolToInchiKey(m).split("-")[0]
        except (RuntimeError, ValueError):
            return None, None
    return (key, Chem.MolToSmiles(m)) if len(key) == 14 else (None, None)


def named(folder):
    s = client()
    records = []
    for name in NAMES:
        special = name.startswith("CHEMBL")
        f = folder / ("HDAC6-chem.json" if special else name + ".json")
        if not f.exists():
            url = (
                BASE + "molecule/" + name + ".json"
                if special
                else "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/"
                + quote(name)
                + "/property/IsomericSMILES,InChIKey,Title/JSON"
            )
            r = s.get(url, timeout=45)
            r.raise_for_status()
            f.write_text(r.text)
        data = json.loads(f.read_bytes())
        if special:
            assert name == data["molecule_chembl_id"]
            smiles = data["molecule_structures"]["canonical_smiles"]
            source = name
        else:
            (row,) = data["PropertyTable"]["Properties"]
            smiles = row["SMILES"]
            source = "CID" + str(row["CID"])
            with rdBase.BlockLogs():
                assert (
                    Chem.MolToInchiKey(Chem.MolFromSmiles(smiles)).split("-")[0]
                    == row["InChIKey"].split("-")[0]
                )
        key, smi = identity(smiles)
        assert key
        records.append(
            {
                "name": name,
                "source": source,
                "key": key,
                "smiles": smi,
                "mass": Descriptors.MolWt(Chem.MolFromSmiles(smi)),
            }
        )
    panel = pd.DataFrame(records)
    assert panel.key.is_unique
    return panel


def raw(folder, k):
    pages = sorted((folder / "hdac").glob(f"hdac{k}_*.json"))
    rows = []
    assert pages
    for page in pages:
        data = json.loads(page.read_bytes())
        assert int(page.stem.split("_")[-1]) == len(rows)
        rows.extend(data["activities"])
    assert (
        len(rows)
        == len({x["activity_id"] for x in rows})
        == data["page_meta"]["total_count"]
    )
    assert all(
        r["target_chembl_id"] == TARGETS[k]
        and r["assay_type"] == "B"
        and r["standard_type"] == "IC50"
        and r["standard_units"] == "nM"
        for r in rows
    )
    return sorted(rows, key=lambda r: r["activity_id"])


def process(folder, table, unmask=False, isoforms=(6, 1)):
    entries = []
    previous = set()
    digest = []
    banned = set(table.key)
    for k in isoforms:
        rows = raw(folder, k)
        digest.append(
            {
                "isoform": k,
                "target": TARGETS[k],
                "records": len(rows),
                "sha256": hashlib.sha256(
                    json.dumps(rows, sort_keys=True, separators=(",", ":")).encode()
                ).hexdigest(),
            }
        )
        for r in rows:
            key, smi = identity(r["canonical_smiles"])
            year = r["document_year"]
            if key and k in (6, 1) and year and year <= DATE:
                previous.add(key)
            if (
                not key
                or not year
                or not r["document_chembl_id"]
                or r["assay_variant_accession"]
                or r["data_validity_comment"]
                or r["potential_duplicate"]
                or r["standard_value"] is None
            ):
                continue
            entry = {
                "key": key,
                "smiles": smi,
                "isoform": k,
                "format": r["bao_label"],
                "assay": r["assay_chembl_id"],
                "paper": r["document_chembl_id"],
                "year": year,
                "relation": r["standard_relation"],
                "molecule": r["molecule_chembl_id"],
            }
            if unmask or (year <= DATE and key not in banned and k in (6, 1)):
                entry["nm"] = float(r["standard_value"])
            entries.append(entry)
    return pd.DataFrame(entries), pd.DataFrame(digest), previous


def paired_ids(df):
    counts = (
        df.loc[df.relation.eq("=") & df.isoform.isin([6, 1])]
        .groupby(["key", "paper"])
        .isoform.nunique()
    )
    return set(counts.loc[counts == 2].index.get_level_values("key"))


def exact(df):
    sub = df.loc[df.relation.eq("=") & df.isoform.isin([6, 1])].copy()
    assert sub.nm.notna().all()
    assert sub.nm.gt(0).all()
    sub["log_nm"] = np.log10(sub.nm)
    a = (
        sub.groupby(["key", "paper", "isoform"])
        .log_nm.median()
        .unstack("isoform")
        .reindex(columns=[6, 1])
        .dropna()
    )
    a.columns = ["six", "one"]
    return a


def split(df, previous, table):
    small = df.loc[df.isoform.isin([6, 1]) & ~df.key.isin(table.key)]
    early = small.loc[small.year <= DATE]
    late = small.loc[(small.year > DATE) & ~small.key.isin(previous)]
    train = paired_ids(early)
    test = paired_ids(late)
    assert train and test and train.isdisjoint(test)
    assert test.isdisjoint(previous)
    return early.loc[early.key.isin(train)], late.loc[late.key.isin(test)]


def describe(df, phase):
    # One representative per connectivity. Use only the corresponding split.
    rows = df.loc[df.relation.eq("=")].sort_values(["key", "smiles", "molecule"])
    return rows.drop_duplicates("key")[["key", "smiles", "molecule"]].assign(
        phase=phase
    )


def prepare(folder):
    panel = named(folder)
    df, digest, previous = process(folder, panel)
    train, test = split(df, previous, panel)
    assert test.nm.isna().all() and df.loc[df.key.isin(panel.key)].nm.isna().all()
    outcomes = exact(train).groupby("key").median()
    assert set(outcomes.index) == set(train.key)
    data = pd.concat(
        [
            describe(train, "train"),
            describe(test, "later"),
            panel.rename(columns={"source": "molecule"})
            .drop(columns=["mass"])
            .assign(phase="panel"),
        ],
        ignore_index=True,
    )
    assert data.key.is_unique
    data["scaffold"] = data.smiles.map(
        lambda smi: MurckoScaffoldSmiles(smiles=smi, includeChirality=False)
    )
    data["seen_scaffold"] = data.scaffold.isin(
        data.loc[data.phase == "train", "scaffold"]
    ) & data.scaffold.ne("")
    data["in_early_records"] = data.key.isin(previous)
    return data.join(outcomes, on="key"), digest, panel


def output(df, name, write):
    txt = df.to_csv(index=False, float_format="%.10g")
    path = HERE / (name + ".csv")
    if write:
        path.write_text(txt)
    elif txt != path.read_text():
        raise ValueError("Reproduction mismatch in " + name)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    catalog, digest, panel = prepare(args.folder)
    output(panel, "panel", args.write)
    output(digest, "sources", args.write)
    output(catalog, "catalog", args.write)
    print(catalog.groupby("phase").size())

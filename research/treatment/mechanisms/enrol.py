"""Build structure families and eligible rows using metadata only."""

import argparse
import hashlib
import os
import sys
from pathlib import Path

import h5py
import numpy as np
import pandas as pd
from rdkit import Chem, DataStructs, RDLogger
from rdkit.Chem.Scaffolds.MurckoScaffold import GetScaffoldForMol
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / x) for x in ("transfer", "lincs")]

# isort: off
from cohort import PROJECTS, chemistry, therapy
from chemical import DRUG_SCREEN, FINGERPRINT, parent_structure, roberta, tokenize
import catalogue
from resources import save
# isort: on

CELL = {"copd": "A549", "osteo": "THP1", "alz": "NPC"}
MATRIX = Path(os.environ["LINCS"]) / "cp_coeff_mat.gctx"
CACHE = Path(os.environ["BRIDGE"])
OTHER = "PC3"
THRESHOLD = 0.65
LABEL = "2026-12-12-RNA"
SPLIT = 0.40


def place(d):
    return therapy(d).parent / "mechanisms"


def loaded(d):
    return pd.read_csv(place(d) / "panel.csv", keep_default_na=False, dtype={"um": str})


def hash_fraction(key):
    return int(hashlib.sha256((LABEL + "|" + key).encode()).hexdigest()[:12], 16) / (
        16**12
    )


def metadata():
    d = chemistry().reset_index()
    d = d[
        d.id.eq(d.parent) & d.canonicalSmiles.notna() & d.drugType.eq("Small molecule")
    ].copy()
    drug = d[["id", "name", "canonicalSmiles", "inchiKey"]].rename(
        columns={"id": "key", "canonicalSmiles": "smiles", "inchiKey": "inchikey"}
    )
    drug["name"] = drug.name.str.lower()
    if not (
        drug.key.is_unique and drug.inchikey.is_unique and drug.inchikey.notna().all()
    ):
        raise ValueError("Missing or repeated chemical IDs")
    joins = catalogue.library().rename(columns={"key": "inchikey"})
    link = drug.merge(joins, on="inchikey", validate="1:m")
    info = catalogue.info()
    eligible = info[
        (info.qc_pass == 1) & info.pert_time.eq(24) & info.pert_dose.between(0.1, 20)
    ]
    with h5py.File(MATRIX, "r") as h:
        ids = h["0/META/COL/id"][:].astype(str).ravel()
    if len(set(ids)) != len(ids) or len(ids) != 718157:
        raise ValueError("Bad signature index")
    joined = eligible[eligible.sig_id.isin(ids)].merge(
        link, on="pert_id", validate="m:1"
    )
    print(
        "Parents",
        len(drug),
        "linked",
        link.key.nunique(),
        "eligible",
        joined.key.nunique(),
        "profiles",
        len(joined),
        flush=True,
    )
    return drug[drug.key.isin(joined.key)].sort_values("key").reset_index(
        drop=True
    ), joined


def component_labels(parents):
    """Union exact parent, connectivity, nontrivial scaffold and near analogues."""
    nodes = []
    edges = []
    seen = {}
    for i, parent in enumerate(parents):
        m = Chem.MolFromSmiles(parent)
        f = FINGERPRINT.GetFingerprint(m)
        similar = np.array(DataStructs.BulkTanimotoSimilarity(f, nodes))
        edges.extend((i, j) for j in np.flatnonzero(similar >= THRESHOLD))
        nodes.append(f)
        scaffold = GetScaffoldForMol(m)
        tags = [("parent", parent), ("inchi", Chem.MolToInchiKey(m)[:14])]
        if scaffold.GetNumHeavyAtoms() >= 8:
            tags.append(("scaffold", Chem.MolToSmiles(scaffold, isomericSmiles=False)))
        for tag in tags:
            first = seen.setdefault(tag, i)
            edges.append((i, first))
    a, b = zip(*edges, strict=True)
    graph = coo_matrix(
        (np.ones(len(edges)), (a, b)), shape=(len(parents), len(parents))
    )
    return connected_components(graph, directed=False)[1]


def exclusions(smiles, inchikey, v):
    parent = parent_structure(smiles)
    m = Chem.MolFromSmiles(smiles)
    if not parent:
        return "", "ambiguous organic structure"
    if Chem.MolToInchiKey(m) != inchikey:
        return parent, "InChIKey mismatch"
    ids = tokenize(smiles, v)
    if v["[UNK]"] in ids:
        return parent, "unknown chemical token"
    if not 2 < len(ids) <= 512:
        return parent, "chemical sequence length"
    return parent, ""


def split(x):
    x = x.copy()
    x["family"] = x.groupby(component_labels(x.parent)).key.transform("min")
    x["seen"] = (
        x.groupby("family")[["prior_rna", "prior_tau"]].transform("max").any(axis=1)
    )
    x["test"] = (~x.seen) & (x.family.map(hash_fraction) < SPLIT)
    if (x.groupby("family").test.nunique() != 1).any() or x.loc[x.test, "seen"].any():
        raise ValueError("Overlap")
    return x


def catalogue_split(drug):
    prior = set()
    for path in catalogue.paths().values():
        r = pd.read_csv(path / "links.csv", keep_default_na=False)
        prior.update(r.loc[r.qc > 0, "linked"].str[:14])
    train = set(
        pd.read_csv(
            DRUG_SCREEN / "results/held_out_predictions.csv", keep_default_na=False
        ).parent
    )
    _, v, _ = roberta()
    RDLogger.DisableLog("rdApp.*")
    try:
        z = [exclusions(r.smiles, r.inchikey, v) for r in drug.itertuples()]
        t = drug.copy()
        t["parent"], t["excluded"] = zip(*z, strict=True)
        t["prior_rna"] = t.inchikey.str[:14].isin(prior)
        t["prior_tau"] = t.parent.isin(train)
        tested = split(t[t.parent.ne("")].copy())
        t = t.merge(
            tested[["key", "family", "seen", "test"]],
            on="key",
            how="left",
            validate="1:1",
        )
    finally:
        RDLogger.EnableLog("rdApp.*")
    return t


def study(frame, joined, s):
    cell = CELL[s]
    ids = set(joined.loc[joined.cell_iname.eq(cell) & joined.pert_dose.eq(10), "key"])
    data = frame[frame.key.isin(ids)].copy()
    panel = (
        data[data.excluded.eq("")]
        .drop(columns="excluded")
        .assign(um="10")
        .reset_index(drop=True)
    )
    for c in ["test", "seen"]:
        panel[c] = panel[c].astype(bool)
    scans = joined[joined.key.isin(panel.key)].copy()
    scans["use"] = np.select(
        [
            (scans.cell_iname == cell) & (scans.pert_dose == 10),
            (scans.cell_iname == OTHER) & (scans.pert_dose == 10),
            (scans.cell_iname == cell) & scans.pert_dose.between(1, 1.2),
        ],
        ["target", "other", "lower"],
        default="",
    )
    cols = [
        "key",
        "use",
        "sig_id",
        "pert_id",
        "cmap_name",
        "cell_iname",
        "pert_time",
        "pert_dose",
        "nsample",
        "inchi_key",
    ]
    scans = scans[scans.use.ne("")][cols].sort_values(["key", "use", "sig_id"])
    if not scans.sig_id.is_unique or set(scans[scans.use == "target"].key) != set(
        panel.key
    ):
        raise ValueError("Signature rows")
    return panel, scans


def run(write):
    drug, joined = metadata()
    frame = catalogue_split(drug)
    print(frame.excluded.value_counts(), frame.groupby(["seen", "test"]).size())
    save(HERE / "linkage.csv", frame, write)
    for d in PROJECTS:
        panel, scans = study(frame, joined, d)
        print(
            d,
            len(panel),
            "max family",
            panel.family.value_counts().max(),
            panel.groupby(["test", "seen"]).family.agg(["size", "nunique"]),
        )
        print(
            scans.merge(panel[["key", "test"]], on="key")
            .groupby(["test", "use"])
            .key.nunique()
        )
        print("repeated names", panel.name.duplicated().sum())
        save(place(d) / "panel.csv", panel, write)
        save(place(d) / "signatures.csv", scans, write)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    run(cli.parse_args().write)

"""Verify compound identities and whole-series splits, without using bronchial labels."""

import argparse
import hashlib
import json
import time
from pathlib import Path
from urllib.parse import quote

import numpy as np
import pandas as pd
import requests
from rdkit import Chem

import bronchial_predict as pred
import context_rank as cr
import warning_sources as s

ROOT = s.HERE / "prediction"
PLAN = "d2b3e137f8605cddc57042b15a7500ccdb274a82"
API = "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/"
SEED = 20122026
SERIES = ("ILD1", "ILD2")
FRACTIONS = (0.5, 1.0)


def cache_path(folder, q):
    return folder / "pubchem" / (hashlib.sha256(q.encode()).hexdigest() + ".json")


def read_lookup(folder, name):
    path = cache_path(folder, name)
    obj = json.loads(path.read_text())
    if (
        name != obj["query"]
        or obj["status"] not in (200, 404)
        or ((obj["status"] == 404) != (not obj["records"]))
    ):
        raise ValueError("Unexpected PubChem result")
    return obj


def cache(folder, names):
    (folder / "pubchem").mkdir(parents=True, exist_ok=True)
    with requests.Session() as client:
        for name in names:
            f = cache_path(folder, name)
            url = API + quote(name, safe="") + "/property/SMILES,InChIKey,Title/JSON"
            if not f.exists():
                time.sleep(0.5)
                r = client.get(url, timeout=50)
                if r.status_code == 404:
                    props = []
                else:
                    r.raise_for_status()
                    props = r.json()["PropertyTable"]["Properties"]
                t = {"query": name, "status": r.status_code, "records": props}
                tmp = f.with_suffix(".part")
                tmp.write_text(json.dumps(t, sort_keys=True) + "\n")
                tmp.replace(f)
                h = r.headers.get("X-Throttling-Control", "")
                if "Red" in h:
                    time.sleep(10)
                elif "Yellow" in h:
                    time.sleep(2)
    return [read_lookup(folder, name) for name in names]


def identity(obj):
    rec = obj["records"]
    v = {"name": obj["query"], "matches": len(rec)}
    if len(rec) != 1:
        return v
    r = rec[0]
    m = Chem.MolFromSmiles(r["SMILES"])
    if not m or Chem.MolToInchiKey(m) != r["InChIKey"]:
        raise ValueError("Unverified key")
    parts = [
        p for p in Chem.GetMolFrags(m, asMols=True) if Chem.MolToSmiles(p) != "[Br-]"
    ]
    if len(parts) != 1:
        raise ValueError("Unexpected multi-component material")
    parent = parts[0]
    return dict(
        **v,
        cid=r["CID"],
        title=r["Title"],
        source=r["InChIKey"],
        smiles=r["SMILES"],
        parent=Chem.MolToInchiKey(parent),
        core=Chem.MolToSmiles(parent),
    )


def structure(t):
    x = (
        t[["parent", "core"]]
        .rename(columns={"parent": "key", "core": "smiles"})
        .drop_duplicates()
        .sort_values("key")
    )
    w, f = cr.roster.chemistry(x)
    ix = pd.Index(x.key).get_indexer(t.parent)
    if min(ix) < 0:
        raise ValueError("Missing structure")
    return w[np.ix_(ix, ix)], f[ix]


def panel(inputs):
    base = s.table(pred.OUT / "levels.csv")
    aliases = pd.DataFrame([identity(i) for i in inputs])
    q = base.merge(aliases, on="name", how="left", validate="m:1")
    if len(q) != 81 or q.matches.isna().any():
        raise ValueError("Lost query")
    v = q[q.matches.eq(1) & q.A549].copy().reset_index(drop=True)
    _, f = structure(v)
    v["key"] = v.id
    v["family"] = f
    v["um"] = v.dose_uM
    v["fold"] = v.series.map(dict(zip(SERIES, range(2), strict=True)))
    if (
        not v.key.is_unique
        or len(v) != 72
        or v.family.nunique() != 67
        or v.groupby("name").family.nunique().max() != 1
    ):
        raise ValueError("Changed identities")
    return v


def split(t, k, f):
    if f not in FRACTIONS or k not in (0, 1):
        raise ValueError("Invalid fold")
    te = t.fold.eq(k).to_numpy()
    available = ~t.family.isin(t.loc[te, "family"]).to_numpy()
    families = np.unique(t.family[available])
    perm = np.random.default_rng(SEED + k).permutation(families)
    tr = t.family.isin(perm[: int(np.ceil(f * len(perm)))]).to_numpy()
    if (
        set(t.family[tr]) & set(t.family[te])
        or set(t.series[tr]) & set(t.series[te])
        or (tr & te).any()
        or min(tr.sum(), te.sum()) < 8
    ):
        raise ValueError("Family or series overlap")
    return np.flatnonzero(tr), np.flatnonzero(te)


def fold_table(t):
    out = []
    for k, label in enumerate(SERIES):
        for f in FRACTIONS:
            a, z = split(t, k, f)
            select = np.full(len(t), "excluded", dtype="<U8")
            select[a] = "train"
            select[z] = "test"
            out.append(
                t[["key", "family"]].assign(receiving=label, fraction=f, role=select)
            )
    return pd.concat(out, ignore_index=True)


def manifest():
    paths = [ROOT / k for k in ["lookups.json", "conditions.csv", "splits.csv"]]
    paths.extend(
        [
            s.HERE / k
            for k in [
                "BRONCHIAL_LEARNING.md",
                "response_inputs.py",
                "bronchial/lock.json",
                "context/inference.json",
            ]
        ]
    )
    paths.extend([s.ROOT / "wider_tests/roster.py", s.ROOT / "morphology/kernels.py"])
    return {
        "plan": PLAN,
        "sha256": {str(p.relative_to(s.ROOT)): s.stamp(p) for p in paths},
    }


def frozen():
    pred.frozen()
    if json.loads((ROOT / "inputs.json").read_text()) != manifest():
        raise ValueError("Changed split")
    return s.table(ROOT / "conditions.csv")


def run(cache_dir, check):
    pred.frozen()
    p = ROOT / "lookups.json"
    if cache_dir:
        records = cache(cache_dir, sorted(set(s.table(pred.OUT / "levels.csv").name)))
        s.save(p, records, check)
    records = json.loads(p.read_text())
    t = panel(records)
    folds = fold_table(t)
    s.save(ROOT / "conditions.csv", t, check)
    s.save(ROOT / "splits.csv", folds, check)
    s.save(ROOT / "inputs.json", manifest(), check)
    frozen()
    print(folds.groupby(["receiving", "fraction", "role"]).size().unstack().to_string())


if __name__ == "__main__":
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--cache", type=Path)
    arg.add_argument("--check", action="store_true")
    params = arg.parse_args()
    run(params.cache, params.check)

"""Resolve identities and assign families before any measurement is loaded."""

import argparse
import hashlib
import json

import numpy as np
import pandas as pd
from rdkit import rdBase

import three_base as shared
from three_base import HERE, L, save, stamp, table

P = HERE / "library"
TRAIN = L / "second_donor/compounds.csv"
TEST = L / "airway/registry.csv"
KNOWN = {
    "TYRPHOSTIN AG 1295",
    "Triacetylresveratrol",
    "Kenpaullone",
    "Indirubin-3'-monooxime",
    "Y-27632",
}
CUT = {"DL-Thiorphan", "Gabexate"}


def lookup():
    p = table(TRAIN)
    q = table(TEST).rename(columns={"inchikey": "key"})
    ids = q.status.eq("eligible")
    if (
        len(p) != 913
        or len(q) != 159
        or not p.um.eq(5).all()
        or not p.key.is_unique
        or ids.sum() != 115
        or not q.key[ids].is_unique
    ):
        raise ValueError("Changed source registry")
    q["matched"] = q.key.str[:14].map(p.groupby(p.key.str[:14]).label.agg(" / ".join))
    overlaps = ids & q.matched.notna()
    if set(q.name[overlaps]) != CUT:
        raise ValueError("Changed overlap")
    q["keep"] = ids & ~overlaps
    q["decision"] = q.status.mask(overlaps, "New PCL overlap")
    q["prior"] = q.name.isin(KNOWN)
    a = q[q.keep]
    cols = ["key", "name", "smiles"]
    if a.prior.sum() != 4 or not a.name.is_unique:
        raise ValueError("Changed known names")
    x = pd.concat(
        [
            p[cols].assign(entry=p.label, library="PCL", prior=False),
            a[cols + ["entry", "prior"]].assign(library="ENZO"),
        ],
        ignore_index=True,
    ).sort_values("key", ignore_index=True)
    if (
        x.isna().any().any()
        or not x.key.is_unique
        or x.name.str.contains("[\n\r]").any()
    ):
        raise ValueError("Incomplete registration")
    with rdBase.BlockLogs():
        families = shared.structural(x)
    x["family"] = x.key.map(families)
    x["test"] = x.library.eq("ENZO")
    x["relative"] = x.family.isin(x.family[x.test])
    if (
        not x.key.str[:14][x.test].is_unique
        or x.key.str[:14][x.test].isin(x.key.str[:14][~x.test]).any()
    ):
        raise ValueError("Overlap")
    x["strict"] = ~x.relative
    if x.strict.sum() != 699 or x.family[x.test].nunique() != 72:
        raise ValueError("Expected 699 training compounds and 72 held families")
    for k in ["strict", "all"]:
        x[k + "_group"] = partition(x[x.strict if k == "strict" else ~x.test]).reindex(
            x.index, fill_value=-1
        )
    return q, x


def priority(k):
    return hashlib.sha256(("library-20261220|" + k).encode()).hexdigest()


def partition(x):
    sizes = x.family.value_counts().to_dict()
    groups = {}
    load = np.zeros(4, int)
    for name in sorted(sizes, key=lambda k: (-sizes[k], priority(k))):
        j = int(load.argmin())
        groups[name] = j
        load[j] += sizes[name]
    return x.family.map(groups)


def split(x, k, fraction):
    if k not in ["strict", "all"] or fraction not in [0.25, 0.5, 1]:
        raise ValueError("Invalid split")
    grp = x[k + "_group"]
    ids = []
    for g in range(4):
        z = sorted(x.family[grp == g].unique(), key=priority)
        ids += z[: int(np.ceil(len(z) * fraction))]
    tr = np.flatnonzero(x.family.isin(ids) & grp.ge(0))
    te = np.flatnonzero(x.test)
    if (
        x.test.iloc[tr].any()
        or set(grp.iloc[tr]) != {0, 1, 2, 3}
        or x.family.iloc[tr].nunique() != len(ids)
        or (k == "strict" and x.family.iloc[tr].isin(x.family.iloc[te]).any())
        or not x.key.is_unique
        or not x.key.is_monotonic_increasing
    ):
        raise ValueError("Invalid transfer")
    return tr, te, grp.iloc[tr].to_numpy(int)


def receipt():
    return {
        q.name: stamp(q)
        for q in [
            TRAIN,
            TEST,
            HERE / "LIBRARY_PLAN.md",
            HERE / "library_base.py",
            HERE / "three_base.py",
            L / "morphology/kernels.py",
            P / "registry.csv",
            P / "keys.csv",
        ]
    }


def frozen():
    if json.loads((P / "inputs.json").read_text()) != receipt():
        raise ValueError("Changed library registration")
    return table(P / "keys.csv")


def run(check):
    q, x = lookup()
    for name, val in [("registry", q), ("keys", x)]:
        save(P / (name + ".csv"), val, check)
    save(P / "inputs.json", receipt(), check)
    x = frozen()
    for k in ("strict", "all"):
        for f in [0.25, 0.5, 1.0]:
            tr, te, folds = split(x, k, f)
            print(
                k,
                f,
                len(tr),
                len(te),
                np.bincount(folds),
                x.family.iloc[tr].nunique(),
                flush=True,
            )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))

"""Assemble a joint comparator panel, without later measurements."""

import argparse
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import RDLogger

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "mechanisms"
sys.path.insert(0, str(BASE))
from enrol import DRUG_SCREEN, component_labels, loaded, parent_structure, place, save

TASKS = ("copd", "osteo", "alz")
N = dict(zip(TASKS, (115, 79, 225), strict=True))
UM = dict(zip(TASKS, (5.0, 3.0, 1.0), strict=True))
ELIGIBLE = dict(zip(TASKS, (64, 38, 123), strict=True))
ROLES = ("initial", "selection")
ROUND = "2026-12-13-feedback"


def directory(d):
    return place(d).parent / "feedback"


def round_dir(d):
    return place(d).parents[1] / "rounds" / ROUND


def read(path, **kw):
    return pd.read_csv(
        path,
        keep_default_na=False,
        float_precision="round_trip",
        dtype={"number": str, "id": str},
        **kw,
    )


def metadata(d):
    root = place(d)
    c = read(root / "function/membership.csv")
    a = c[c.um.eq(UM[d])].copy().reset_index(drop=True)
    if len(a) != N[d] or not a.inchi.is_unique or not a.id.is_unique:
        raise ValueError("Unexpected parent panel")
    if d == "copd":
        s = read(root.parent / "cell_state/observed.csv", usecols=["key", "seen_z05"])
        q = (
            s.set_index("key", verify_integrity=True)
            .loc[a.inchi, "seen_z05"]
            .to_numpy(float)
        )
        early = np.tanh(q / 1.96)
    elif d == "osteo":
        s = read(root.parent / "morphology/responses.csv", usecols=["number", "mts0"])
        q = (
            s.set_index("number", verify_integrity=True)
            .loc[a.number, "mts0"]
            .to_numpy(float)
        )
        early = np.tanh((q - 0.8) / 0.2)
    else:
        s = read(root.parent / "glia/first.csv", usecols=["code", "margin"])
        q = (
            s.set_index("code", verify_integrity=True)
            .loc[a.id, "margin"]
            .to_numpy(float)
        )
        early = np.tanh(q / 0.2)
    out = a[["id", "name", "um", "inchi", "eligible", "key"]].copy()
    out["study"] = d
    out["parent"] = a.smiles.map(parent_structure)
    out["initial_value"] = q
    out["early"] = early
    if not np.isfinite(q).all() or out.parent.eq("").any():
        raise ValueError("Missing input")
    return out


def assign(a, target):
    if target not in TASKS:
        raise ValueError("Target")
    held = a.study.eq(target)
    remove = a.group.isin(a.loc[held & a.use, "group"])
    source = a.use & ~held & ~remove
    order = sorted(
        a.group[source].unique(),
        key=lambda f: hashlib.sha256(("feedback13|" + f).encode()).digest(),
    )
    role = {f: ROLES[int(i % 3 == 2)] for i, f in enumerate(order)}
    r = np.where(
        held & a.use,
        "target",
        np.where(source, a.group.map(role), np.where(a.use, "overlap", "excluded")),
    )
    q = a.assign(role=r)
    keep = q[q.role.isin([*ROLES, "target"])]
    if keep.groupby("group").role.nunique().max() != 1:
        raise ValueError("Family leakage")
    for d in set(TASKS) - {target}:
        for stage in ROLES:
            if sum((q.study == d) & (q.role == stage)) < 5:
                raise ValueError("Insufficient examples")
    return r


def graph():
    roots = read(BASE / "linkage.csv")
    roots = roots[roots.parent.ne("")].reset_index(drop=True)
    tau = read(
        DRUG_SCREEN / "results/held_out_predictions.csv", usecols=["parent"]
    ).parent
    if len(tau) != 1516 or not tau.is_unique:
        raise ValueError("Neuronal panel")
    trained = set()
    for d in TASKS:
        t = loaded(d)
        trained.update(t.loc[~t.test, "key"])
    if not trained <= set(roots.key):
        raise ValueError("Incomplete training history")
    p = pd.concat([metadata(d) for d in TASKS], ignore_index=True)
    labels = component_labels(
        pd.concat([roots.parent, tau, p.parent], ignore_index=True)
    )
    ids = labels[-len(p) :]
    p["group"] = p.groupby(ids).inchi.transform("min")
    p["any_rna"] = np.isin(ids, labels[: len(roots)][roots.key.isin(trained)])
    p["tau"] = np.isin(ids, labels[len(roots) : len(roots) + len(tau)])
    p["use"] = p.eligible & ~p.any_rna & ~p.tau
    if p[p.use].groupby("study").size().to_dict() != ELIGIBLE:
        raise ValueError("Family count changed")
    for d in TASKS:
        p[d] = assign(p, d)
        print(d, "\n", p.groupby(["study", d]).size().unstack(fill_value=0))
    return p


def panel(target):
    a = read(HERE / "membership.csv")
    np.testing.assert_array_equal(a[target], assign(a, target))
    return a[a[target].isin([*ROLES, "target"])].copy().rename(columns={target: "role"})


if __name__ == "__main__":
    arg = argparse.ArgumentParser()
    arg.add_argument("--write", action="store_true")
    RDLogger.DisableLog("rdApp.*")
    save(HERE / "membership.csv", graph(), arg.parse_args().write)

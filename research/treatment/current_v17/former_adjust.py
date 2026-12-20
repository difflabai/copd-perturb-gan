"""Fit the prespecified sensitivity models without loading the clinical slopes."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

import airway_data as a
import airway_direction as ad
import former_data as fd
import former_labels as fl
import lung_fit as fit

PLAN = "553a0230f058fa372b11e1608697a7276f8dec61"
VARS = {
    "quit": ["years_quit"],
    "history": ["years_quit", "pack_years"],
    "extended": ["years_quit", "pack_years", "age", "male"],
}
ROOT = fd.OUT / "adjusted"
PATH = ROOT / "models"
WEIGHTS = ROOT / "weights.csv.gz"
LOCK = ROOT / "lock.json"


def load(folder, src):
    payload = fl.load(folder)
    a.source.validate(src, a.rep.OTHER)
    m, x, k = a.rep.small_former(src)
    genes = a.rep.symbols(
        src,
        {"small_current": a.rep.small_current(src), "small_former": (m, x, k)},
        False,
    )
    observed = a.source.mapped(x, k.map(genes)).loc[:, payload["genes"]]
    if not m.index.is_unique or not observed.index.equals(m.index):
        raise ValueError("Participant mismatch")
    np.testing.assert_array_equal(payload["labels"], m.copd.to_numpy(int))
    np.testing.assert_array_equal(payload["data"], observed.to_numpy(float))
    return payload, m


def remove(x, v, train):
    u = np.column_stack([np.ones(len(x)), v])
    if not np.isfinite(u).all() or len(np.unique(train)) != len(train):
        raise ValueError("Non-finite or repeated samples")
    b, _, rank, _ = np.linalg.lstsq(u[train], x[train], rcond=None)
    if rank != u.shape[1] or len(train) - rank < 8:
        raise ValueError("Insufficient residual space")
    out = x - u @ b
    if np.max(abs(u[train].T @ out[train])) > 1e-6:
        raise ValueError("Adjustment failed")
    return out


def spaces(t, m, key):
    v = m[VARS[key]].to_numpy(float)
    for i in fl.FOLDS:
        tr = t[f"all_{i}"]
        te = t[f"test_{i}"]
        name = f"quit-{key}-{i}"
        x = remove(t["data"], v, tr)
        sp, *_ = a.ld.create(x, t["labels"], tr, te, t["genes"], name)
        yield sp, x


def path(sp, seed):
    return PATH / f"{sp.name}-{seed}.npz"


def verify(z, sp, seed):
    if fit.verify(z, a.ARM, sp.name, seed, sp.signature()) != "completed":
        raise ValueError("Retain failed fit and do not score an incomplete model")


def train(t, m, seed, check, resume):
    PATH.mkdir(exist_ok=True, parents=True)
    for key in VARS:
        for sp, _ in spaces(t, m, key):
            p = path(sp, seed)
            if resume and p.exists():
                with np.load(p, allow_pickle=False) as z:
                    verify(z, sp, seed)
                continue
            state = fit.fit(sp, a.ARM, seed)
            if check:
                with np.load(p, allow_pickle=False) as z:
                    if set(z) != set(state):
                        raise ValueError("Changed fitted state")
                    for k, v in state.items():
                        np.testing.assert_array_equal(v, z[k])
            else:
                with p.open("xb") as stream:
                    np.savez_compressed(stream, **state)
            verify(state, sp, seed)
            print(sp.name, seed, "completed", flush=True)


def lock(t, m, check):
    hashes = {}
    out = {"gene": t["genes"]}
    rows = []
    for key, cols in VARS.items():
        x = remove(t["data"], m[cols].to_numpy(), np.arange(len(m)))
        # Preserve the original control-minus-COPD sign until scoring.
        out[key + "_" + ad.EVERYONE] = ad.contrast(t["labels"], x)
        directions = []
        for sp, x in spaces(t, m, key):
            tr = sp.train
            states = []
            for seed in a.SEEDS:
                p = path(sp, seed)
                with np.load(p, allow_pickle=False) as z:
                    verify(z, sp, seed)
                    states.append(
                        {name: z[name] for name in z if name.startswith("support_")}
                    )
                hashes[p.name] = a.cd.stamp(p)
            beta = ad.coefficient(sp.coord[tr], x[tr])
            d = ad.direction(sp.coord[tr], states, beta, x[tr], sp.labels[tr])
            directions.append(d)
            rows.append(
                {
                    "scope": key,
                    "fold": sp.name,
                    "training": len(tr),
                    "held": len(sp.test),
                    "residual_df": len(tr) - len(cols) - 1,
                    "projection": ad.unit(d[ad.PG]) @ ad.unit(d[ad.MAP]),
                    "direct": ad.unit(d[ad.PG]) @ ad.unit(d[ad.RAW]),
                    "relative_size": np.linalg.norm(d[ad.PG])
                    / np.linalg.norm(d[ad.MAP]),
                }
            )
        for method in ad.METHODS:
            out[key + "_" + method] = np.mean([v[method] for v in directions], axis=0)
    if len(hashes) != 18:
        raise ValueError("Incomplete comparison")
    a.cd.publish(WEIGHTS, pd.DataFrame(out), check)
    a.cd.publish(ROOT / "agreement.csv", pd.DataFrame(rows), check)
    files = [
        "FORMER_QUIT_PLAN.md",
        "former_adjust.py",
        "airway_data.py",
        "lung_data.py",
        "lung_fit.py",
        "airway_direction.py",
        "label_fit.py",
        "former/adjusted/weights.csv.gz",
        "former/adjusted/agreement.csv",
    ]
    a.cd.publish(
        LOCK,
        {
            "plan": PLAN,
            "arm": a.ARM,
            "version": fit.VERSION,
            "wheel": fit.WHEEL_SHA256,
            "models": hashes,
            "sha256": {name: a.cd.stamp(a.HERE / name) for name in files},
        },
        check,
    )
    print(len(hashes), "adjusted fits verified")


def frozen():
    fit.eligible()
    record = json.loads(LOCK.read_text())
    if (
        record["plan"] != PLAN
        or record["arm"] != a.ARM
        or record["version"] != fit.VERSION
        or len(record["models"]) != 18
    ):
        raise ValueError("Incorrect controls")
    for root, k in [(a.HERE, "sha256"), (PATH, "models")]:
        for name, digest in record[k].items():
            if a.cd.stamp(root / name) != digest:
                raise ValueError(f"Changed {name}")
    return a.cd.read(WEIGHTS).set_index("gene", verify_integrity=True).astype(float)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("src", type=Path)
    p.add_argument("--seed", type=int, choices=a.SEEDS)
    p.add_argument("--lock", action="store_true")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--resume", action="store_true")
    g.add_argument("--check", action="store_true")
    args = p.parse_args()
    t, m = load(args.folder, args.src)
    if args.lock:
        lock(t, m, args.check)
    else:
        for seed in (args.seed,) if args.seed else a.SEEDS:
            train(t, m, seed, args.check, args.resume)

"""Fit the same mixed-label Unified v21 model on paired exposure changes."""

import argparse
import json

import numpy as np
import pandas as pd

import airway_direction as ad
import lung_fit as lf
import smoke_data as sd
from reconstruct import coefficient
from smoke_data import GROUP, PEOPLE, P
from three_base import HERE, save, stamp, table

SEEDS = lf.SEEDS
ARM = lf.PRIMARY
MODEL = P / "models"


def path(name, s):
    return MODEL / f"{name}-{s}.npz"


def load(sp, s):
    with np.load(path(sp.name, s), allow_pickle=False) as db:
        a = {k: db[k] for k in db}
    if lf.verify(a, ARM, sp.name, s, sp.signature()) != "completed":
        raise ValueError("Incomplete training")
    return a


def jobs(choose):
    a, x, signatures = sd.frozen()
    for p in PEOPLE:
        if choose and p != choose:
            continue
        for g in GROUP:
            sp, mask, t = sd.training(a, x.to_numpy().T, x.index.to_numpy(str), p, g)
            if sp.signature() != signatures[sp.name]:
                raise ValueError("Different training data")
            yield p, g, sp, mask, t, x.index


def run(person, refit, check):
    lf.eligible()
    MODEL.mkdir(exist_ok=True, parents=True)
    for p, g, sp, mask, t, names in jobs(person):
        for s in SEEDS:
            f = path(sp.name, s)
            if refit and (check or not f.exists()):
                state = lf.fit(sp, ARM, s)
                status = lf.verify(state, ARM, sp.name, s, sp.signature())
                if check:
                    old = load(sp, s)
                    if set(old) != set(state) or any(
                        b.tobytes() != old[k].tobytes()
                        or b.shape != old[k].shape
                        or b.dtype != old[k].dtype
                        for k, b in state.items()
                    ):
                        raise ValueError("Changed trained weights")
                else:
                    np.savez_compressed(f, **state)
                if status != "completed":
                    raise ValueError("Retain failed run")
            load(sp, s)
            print(sp.name, s, "verified", flush=True)
    if person:
        return
    vector = []
    records = []
    for p, g, sp, mask, t, names in jobs(None):
        z = sp.coord[mask]
        y = sp.labels[mask]
        beta = coefficient(z, t)
        outputs = ad.direction(z, [load(sp, s) for s in SEEDS], beta, t, y)
        a = outputs[ad.MAP]
        for name, u in outputs.items():
            records.append(
                {
                    "label": name,
                    "group": g,
                    "held": p,
                    "norm": float(np.linalg.norm(u) / np.linalg.norm(a)),
                    "cosine": float(ad.unit(a) @ ad.unit(u)),
                    "measured": float(ad.unit(u) @ ad.unit(outputs[ad.RAW])),
                }
            )
        vector.append(
            pd.DataFrame(outputs, index=names).reset_index().assign(held=p, group=g)
        )
    save(P / "directions.csv.gz", pd.concat(vector, ignore_index=True), check)
    save(P / "training.csv", pd.DataFrame(records), check)
    save(P / "lock.json", manifest(), check)


def manifest():
    q = sorted(MODEL.glob("*.npz"))
    if len(q) != 12:
        raise ValueError("Require all fit files")
    return {
        f.name: stamp(f)
        for f in [
            *q,
            P / "directions.csv.gz",
            P / "training.csv",
            P / "inputs.json",
            HERE / "smoke_fit.py",
            HERE / "reconstruct.py",
            HERE / "airway/directions.json",
        ]
    }


def frozen():
    a, x, _ = sd.frozen()
    if json.loads((P / "lock.json").read_text()) != manifest():
        raise ValueError("Changed models")
    return a, x, table(P / "directions.csv.gz")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--person", type=int, choices=PEOPLE)
    p.add_argument("--refit", action="store_true")
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))

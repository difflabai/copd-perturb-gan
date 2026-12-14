"""Apply the same condition-aware ALZ engine and compare complete held-out donors."""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from cohort import HERE, spaces, untreated

sys.path.insert(0, str(HERE.parent / "current_v17"))
from diagnose import centers, empirical, measure, mix, norm
from v17 import SEEDS, STEPS, configuration, fit, replay


def trained(space, seed, train=False):
    path = HERE / "fit" / f"{space.name}-{seed}.npz"
    if train and not path.exists():
        result = fit(space, seed)
        replay(result)
        path.parent.mkdir(exist_ok=True)
        tmp = path.with_suffix(".tmp")
        with tmp.open("wb") as stream:
            np.savez_compressed(stream, **result)
        tmp.replace(path)
    with np.load(path) as state:
        assert state["training_sha256"].item() == space.signature()
        assert int(state["seed"]) == seed
        replay(state)
        return {step: state[f"support_{step}"].astype(float) for step in STEPS}


def tables(folder, train):
    configuration()
    _, data, _ = untreated(folder)
    rows = []
    refs = {}
    for space in spaces(folder):
        observed, held = [
            empirical(space.coord[idx], space.labels[idx], space.donor[idx])
            for idx in (space.train, space.test)
        ]
        samples = [("pooled", 0, 0, [mix(observed)] * 2), ("empirical", 0, 0, observed)]
        for seed in SEEDS:
            for step, p in trained(space, seed, train).items():
                samples.append(
                    ("v17", seed, step, [(x, np.full(len(x), 1 / len(x))) for x in p])
                )
        raw = data.T.iloc[space.train]
        y = space.labels[space.train]
        refs[space.name + "-raw"] = pd.Series(
            norm((raw[y == 1].mean() - raw[y == 0].mean()).to_numpy()), index=data.index
        )
        for method, seed, step, pred in samples:
            rows.append(
                {
                    "fold": space.name,
                    "method": method,
                    "seed": seed,
                    "updates": step,
                    **measure(held, pred),
                }
            )
            if method == "empirical" or step == STEPS[-1]:
                v = centers(pred)
                column = space.name + "-" + (str(seed) if seed else method)
                refs[column] = pd.Series(
                    norm(space.dual @ (v[1] - v[0])), index=space.genes
                )
    frame = pd.DataFrame(rows)
    mean = (
        frame.drop(columns=["fold", "seed"])
        .groupby(["method", "updates"], as_index=False)
        .mean()
    )
    return {
        "directions": pd.DataFrame(refs).fillna(0).rename_axis("gene").reset_index(),
        "diagnostics": frame,
        "learning": mean,
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--train", action="store_true")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    for key, df in tables(args.folder, args.train).items():
        path = HERE / (key + ".csv")
        payload = df.to_csv(index=False, float_format="%.10g")
        if args.write:
            path.write_text(payload)
        else:
            assert path.read_text() == payload
        print(key, len(df))

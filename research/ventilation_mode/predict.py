"""Predict both observed changes for each held-out patient."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from cohort import FEATURES, HERE, people, table, training
from fit_mode import SPEC_FILE
from sklearn.linear_model import Ridge

sys.path.insert(0, str(HERE.parent / "exertional_oxygen"))
from forecast_walks import allocate
from redraw import draws

MEASURES = ["walk_gain_m", "co2_rise_mmhg", "p_walk", "p_rise", "p_joint"]
COMPARATORS = ["training_changes", "neighbors4", "ridge_residuals", "unchanged"]


def readout(changes, weights):
    walk = changes[:, 0] >= 30
    rise = changes[:, 1] >= 5
    values = np.column_stack((changes, walk, rise, walk & ~rise))
    return np.average(values, weights=weights, axis=0)


def local(samples, changes, targets, k):
    return np.array(
        [
            readout(changes, allocate(-np.square(samples - target).sum(axis=1), k))
            for target in targets
        ]
    )


def generated(a, draw, x):
    targets = (x - a["mean"][:3]) / a["sd"][:3]
    changes = draw[:, 3:].astype(float) * a["sd"][3:] + a["mean"][3:]
    return local(draw[:, :3].astype(float), changes, targets, 128)


def simple(raw, x):
    features, changes = raw[:, :3], raw[:, 3:]
    mean, sd = features.mean(axis=0), features.std(axis=0)
    z, q = (features - mean) / sd, (x - mean) / sd
    ridge = Ridge(alpha=1).fit(z, changes)
    residuals = changes - ridge.predict(z)
    w = np.ones(len(raw))
    return {
        "training_changes": np.tile(readout(changes, w), (len(x), 1)),
        "neighbors4": local(z, changes, q, 4),
        "ridge_residuals": np.array(
            [readout(p + residuals, w) for p in ridge.predict(q)]
        ),
        "unchanged": np.zeros((len(x), len(MEASURES))),
    }


def forecasts(cache, replay):
    torch.set_num_threads(1)
    d = people(cache)
    spec = json.loads(SPEC_FILE.read_bytes())
    rows = []
    for fold in range(4):
        held = d.loc[d.fold == fold, FEATURES]
        x = held.to_numpy(float)
        raw, digest = training(d, fold)
        predictions = {} if replay else simple(raw, x)
        for variant in spec["variants"]:
            pooled = {}
            for seed in spec["seeds"]:
                path = HERE / "weights" / f"fold{fold}-{variant}-{seed}.npz"
                with np.load(path) as a:
                    assert a["input_sha256"].item() == digest
                    if replay:
                        old, new = draws(a, spec, variant, seed)
                        samples = {"3000": old, "fresh": new}
                    else:
                        samples = {str(s): a[f"draws_{s}"] for s in (750, 1500, 3000)}
                    for name, draw in samples.items():
                        pooled.setdefault(name, []).append(generated(a, draw, x))
            for name, seed_values in pooled.items():
                predictions[f"{variant}_{name}"] = np.mean(seed_values, axis=0)
        for method, values in predictions.items():
            rows.append(
                pd.DataFrame(values, index=held.index, columns=MEASURES)
                .assign(fold=fold, method=method)
                .reset_index()
            )
    return pd.concat(rows).sort_values(["method", "participant"]).reset_index(drop=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    p.add_argument("--replay", action="store_true")
    args = p.parse_args()
    result = forecasts(args.cache, args.replay)
    if args.replay:
        old = result[result.method.str.endswith("_3000")].reset_index(drop=True)
        table_file = pd.read_csv(HERE / "forecasts.csv")
        expected = table_file[table_file.method.isin(old.method)].reset_index(drop=True)
        pd.testing.assert_frame_equal(old, expected, rtol=1e-10, atol=1e-10)
        result = result[result.method.str.endswith("_fresh")]
    table(result, "fresh.csv" if args.replay else "forecasts.csv", args.write)

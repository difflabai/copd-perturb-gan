"""Freeze predictions for every integer control time before reading the test panel."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.linear_model import Ridge
from source import HERE, table, train_values, training

sys.path.insert(0, str(HERE.parent / "exertional_oxygen"))
from fit_walks import SPEC_FILE
from forecast_walks import allocate
from redraw import draws

GRID = np.arange(181)
COLUMNS = ["mean_gain", "p8", "p4"]


def outcomes(y):
    return np.column_stack([y, y >= 7.5, y >= 3.5])


def neighbors(pairs, k):
    x, y = pairs.T
    values = outcomes(y)
    return np.stack([allocate(-np.abs(x - t), k) @ values / k for t in GRID])


def predict(cache, write):
    torch.set_num_threads(1)
    spec = json.loads(SPEC_FILE.read_bytes())
    pairs, digest = train_values(training(cache))
    x, y = pairs.T
    z = (x - x.mean()) / x.std()
    model = Ridge(alpha=1).fit(z[:, None], y)
    residual = y - model.predict(z[:, None])
    ridge_mean = model.predict(((GRID - x.mean()) / x.std())[:, None])
    overall = np.tile(outcomes(y).mean(axis=0), (len(GRID), 1))
    forecasts = {
        "average": overall,
        "shortest": overall,
        "three_neighbors": neighbors(pairs, 3),
        "ridge": np.array([outcomes(residual + m).mean(axis=0) for m in ridge_mean]),
    }
    for variant in spec["variants"]:
        predictions = {}
        for seed in spec["seeds"]:
            with np.load(HERE / "weights" / f"cycle-{variant}-{seed}.npz") as archive:
                assert archive["input_sha256"].item() == digest
                np.testing.assert_array_equal(archive["mean"], pairs.mean(axis=0))
                np.testing.assert_array_equal(archive["sd"], pairs.std(axis=0))
                old, fresh = draws(archive, spec, variant, seed)
                for step, sample in [
                    (750, archive["draws_750"]),
                    (1500, archive["draws_1500"]),
                    (3000, old),
                    ("fresh", fresh),
                ]:
                    generated = sample.astype(float) * archive["sd"] + archive["mean"]
                    predictions.setdefault(step, []).append(neighbors(generated, 128))
        for step, values in predictions.items():
            forecasts[f"{variant}_{step}"] = np.mean(values, axis=0)

    rows = []
    for method, values in forecasts.items():
        frame = pd.DataFrame(values, columns=COLUMNS)
        frame["priority"] = -GRID if method == "shortest" else frame.p8
        rows.append(
            frame.assign(method=method, plb=GRID)[
                ["method", "plb", *COLUMNS, "priority"]
            ]
        )
    table(pd.concat(rows), "forecasts.csv", write)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    predict(args.cache, args.write)

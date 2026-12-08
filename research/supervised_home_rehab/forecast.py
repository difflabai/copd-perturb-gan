"""Freeze both potential-outcome forecasts using only held patients' baseline inputs."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.linear_model import Ridge

from fit_home import SPEC_FILE
from trial import FEATURES, HERE, baseline, development, table

sys.path.insert(0, str(HERE.parent / "exertional_oxygen"))
from forecast_walks import allocate
from redraw import draws


def ridge_predict(raw, x):
    f = raw[:, :-1]
    mean, sd = f.mean(axis=0), f.std(axis=0)
    ridge = Ridge(alpha=1).fit((f - mean) / sd, raw[:, -1])
    return ridge.predict((x - mean) / sd)


def conditional(samples, archive, x):
    targets = (x - archive["mean"][:-1]) / archive["sd"][:-1]
    y = samples[:, -1].astype(float) * archive["sd"][-1] + archive["mean"][-1]
    return np.array(
        [
            np.average(
                y,
                weights=allocate(
                    -np.square(samples[:, :-1].astype(float) - target).sum(axis=1), 128
                ),
            )
            for target in targets
        ]
    )


def forecast(cache, replay, write):
    torch.set_num_threads(1)
    spec = json.loads(SPEC_FILE.read_bytes())
    d = baseline(cache)
    held = d[d.held]
    x = held[FEATURES].to_numpy(float)
    by_arm = {}
    for arm in [1, 2]:
        raw, digest = development(cache, d, arm)
        model = {}
        if not replay:
            model["training_mean"] = np.repeat(raw[:, -1].mean(), len(x))
            model["ridge"] = ridge_predict(raw, x)
        for setting in spec["variants"]:
            pooled = {}
            for seed in spec["seeds"]:
                path = HERE / "weights" / f"arm{arm}-{setting}-{seed}.npz"
                with np.load(path) as a:
                    assert a["input_sha256"].item() == digest
                    if replay:
                        old, new = draws(a, spec, setting, seed)
                        samples = {"3000": old, "fresh": new}
                    else:
                        samples = {
                            str(step): a[f"draws_{step}"] for step in (750, 1500, 3000)
                        }
                    for step, sample in samples.items():
                        pooled.setdefault(step, []).append(conditional(sample, a, x))
            model.update(
                {f"{setting}_{step}": np.mean(v, axis=0) for step, v in pooled.items()}
            )
        by_arm[arm] = model
    records = []
    for method, first in by_arm[1].items():
        second = by_arm[2][method]
        offers = (second > first).astype(float) + 0.5 * (second == first)
        records.append(
            pd.DataFrame(
                {
                    "participant": held.index,
                    "method": method,
                    "gain_arm1": first,
                    "gain_arm2": second,
                    "offer_arm2": offers,
                }
            )
        )
    outputs = pd.concat(records).sort_values(["method", "participant"])
    if replay:
        saved = pd.read_csv(HERE / "forecasts.csv")
        for method in ("primary_3000", "challenger_3000"):
            cols = ["gain_arm1", "gain_arm2", "offer_arm2"]
            a = outputs[outputs.method == method].set_index("participant")
            b = saved[saved.method == method].set_index("participant").loc[a.index]
            np.testing.assert_allclose(a[cols], b[cols], rtol=1e-10, atol=1e-11)
    table("fresh.csv" if replay else "forecasts.csv", outputs, write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--replay", action="store_true")
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    forecast(args.cache, args.replay, args.write)

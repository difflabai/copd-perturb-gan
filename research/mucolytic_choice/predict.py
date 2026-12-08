"""Freeze pretreatment drug choices and arm-specific probabilities in later recruits."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.linear_model import LogisticRegression
from source import ARMS, FEATURES, HERE, inputs, patients, save

sys.path.insert(0, str(HERE.parent / "exertional_oxygen"))
from fit_walks import SPEC_FILE
from forecast_walks import allocate
from redraw import draws


def forecast(cache, write):
    torch.set_num_threads(1)
    dev, held = patients(cache, "training"), patients(cache, "baseline")
    assert set(dev.id).isdisjoint(held.id)
    x = dev[FEATURES].to_numpy(float)
    center, sd = x.mean(0), x.std(0)
    target = (held[FEATURES].to_numpy(float) - center) / sd
    spec = json.loads(SPEC_FILE.read_bytes())
    predictions = {}
    for arm in ARMS:
        group = dev.loc[dev.arm.eq(arm)]
        real, digest = inputs(group)
        y = group.success.to_numpy(int)
        values = {"arm_mean": np.full(len(held), y.mean())}
        if len(np.unique(y)) == 2:
            model = LogisticRegression(C=1).fit(
                (group[FEATURES].to_numpy(float) - center) / sd, y
            )
            values["logistic"] = model.predict_proba(target)[:, 1]
        else:
            values["logistic"] = np.full(len(held), (y.sum() + 0.5) / (len(y) + 1))
        for variant in spec["variants"]:
            both = {}
            for seed in spec["seeds"]:
                with np.load(HERE / "weights" / f"{arm}-{variant}-{seed}.npz") as a:
                    assert a["input_sha256"].item() == digest and a["arm"].item() == arm
                    np.testing.assert_array_equal(real.mean(0), a["mean"])
                    np.testing.assert_array_equal(real.std(0), a["sd"])
                    old, fresh = draws(a, spec, variant, seed)
                    for step, sample in [
                        (750, a["draws_750"]),
                        (1500, a["draws_1500"]),
                        (3000, old),
                        ("fresh", fresh),
                    ]:
                        data = sample.astype(float) * a["sd"] + a["mean"]
                        baseline = (data[:, : len(FEATURES)] - center) / sd
                        success = (data[:, -2] >= 1) & (data[:, -1] >= 2)
                        p = [
                            allocate(-np.square(baseline - row).sum(axis=1), 256)
                            @ success
                            / 256
                            for row in target
                        ]
                        both.setdefault(step, []).append(
                            np.array(p) * group.complete.mean()
                        )
            for step, estimates in both.items():
                values[f"{variant}_{step}"] = np.mean(estimates, axis=0)
        for method, probability in values.items():
            predictions.setdefault(method, held[["id"]].copy())[arm] = probability
    frames = []
    for method, frame in predictions.items():
        frame["choice"] = np.where(frame.NAC > frame.AMB, "NAC", "AMB")
        frames.append(frame.assign(method=method))
    out = pd.concat(frames, ignore_index=True)
    assert (
        out[["NAC", "AMB"]].ge(0).all().all() and out[["NAC", "AMB"]].le(1).all().all()
    )
    save(out, "forecasts.csv", write)
    print(out.groupby(["method", "choice"]).size().unstack(fill_value=0))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    forecast(a.cache, a.write)

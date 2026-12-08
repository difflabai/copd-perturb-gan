"""Freeze both treatment-arm probabilities at each held baseline."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.linear_model import LogisticRegression
from source import ARMS, HERE, development, inputs, save, source, split

sys.path.insert(0, str(HERE.parent / "exertional_oxygen"))
from fit_walks import SPEC_FILE
from forecast_walks import allocate
from redraw import draws


def probabilities(dev, held):
    x = dev.baseline.to_numpy()
    scale = x.std()
    assert scale > 0
    spec = json.loads(SPEC_FILE.read_bytes())
    predictions = {}
    for arm in ARMS:
        group = dev.loc[dev.arm.eq(arm)]
        reply = group.improvement.round(2).ge(4).astype(int)
        rates = {"average": np.repeat(reply.mean(), len(held))}
        rates["worse_first"] = rates["average"]
        if reply.nunique() == 1:
            rates["logistic"] = np.repeat(
                (reply.sum() + 0.5) / (len(reply) + 1), len(held)
            )
        else:

            def standardize(series):
                return ((series.to_numpy() - x.mean()) / scale)[:, None]

            model = LogisticRegression(C=1).fit(standardize(group.baseline), reply)
            rates["logistic"] = model.predict_proba(standardize(held.baseline))[:, 1]
        raw, digest = inputs(group)
        for variant in spec["variants"]:
            per_step = {}
            for seed in spec["seeds"]:
                with np.load(
                    HERE / "weights" / f"{arm}-{variant}-{seed}.npz"
                ) as archive:
                    assert digest == archive["input_sha256"].item()
                    np.testing.assert_array_equal(raw.mean(axis=0), archive["mean"])
                    np.testing.assert_array_equal(raw.std(axis=0), archive["sd"])
                    final, fresh = draws(archive, spec, variant, seed)
                    for step, sample in [
                        (750, archive["draws_750"]),
                        (1500, archive["draws_1500"]),
                        (3000, final),
                        ("fresh", fresh),
                    ]:
                        base, improvement = (
                            sample.astype(float) * archive["sd"] + archive["mean"]
                        ).T
                        responder = improvement >= 4
                        probability = [
                            allocate(-abs(base - b), 128) @ responder / 128
                            for b in held.baseline
                        ]
                        per_step.setdefault(step, []).append(
                            np.array(probability) * len(raw) / len(group)
                        )
            rates.update(
                {
                    f"{variant}_{step}": np.mean(values, axis=0)
                    for step, values in per_step.items()
                }
            )
        for method, values in rates.items():
            predictions.setdefault(method, held[["id", "baseline"]].copy())[arm] = (
                values
            )
    for method, prediction in predictions.items():
        prediction["difference"] = prediction.active - prediction.placebo
        priority = (
            prediction.baseline if method == "worse_first" else prediction.difference
        )
        prediction["selected"] = allocate(priority, len(held) // 2)
        prediction["method"] = method
    return pd.concat(predictions.values(), ignore_index=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(1)
    path = source(args.cache)
    frame = split(path)
    forecast = probabilities(
        development(path, frame), frame.loc[frame.split.eq("held")]
    )
    save(forecast, "forecasts.csv", args.write)

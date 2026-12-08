"""Forecast event risk at each fixed dose using only the development trial."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.linear_model import LogisticRegression
from trial import DEV, DOSES, ENDPOINTS, HERE, inputs, margins, record, save

sys.path.insert(0, str(HERE.parent / "exertional_oxygen"))
from fit_walks import SPEC_FILE
from redraw import draws


def design(k):
    return np.column_stack((k > 0, np.where(k > 0, k - 2, 0))).astype(float)


def forecast(cache, write):
    spec = json.loads(SPEC_FILE.read_bytes())
    dev = margins(record(cache, DEV))
    torch.set_num_threads(1)
    rows = []
    for endpoint in ENDPOINTS:
        frame = dev[dev.endpoint == endpoint]
        raw, digest = inputs(dev, endpoint)
        x, y = design(raw[:, 0]), raw[:, 1]
        mu, sd = x.mean(0), x.std(0)
        z, target = (x - mu) / sd, (design(np.arange(4)) - mu) / sd
        arm = (frame.affected / frame.n).to_numpy()
        active = frame.iloc[1:]
        predictions = {
            "same_dose": arm,
            "pooled_active": np.r_[
                arm[0], np.repeat(active.affected.sum() / active.n.sum(), 3)
            ],
            "overall": np.repeat(y.mean(), 4),
            "logistic": LogisticRegression(C=1).fit(z, y).predict_proba(target)[:, 1],
        }
        for variant in spec["variants"]:
            steps = {}
            for seed in spec["seeds"]:
                with np.load(
                    HERE / "weights" / f"{endpoint}-{variant}-{seed}.npz"
                ) as a:
                    assert (
                        a["input_sha256"].item() == digest
                        and a["arm"].item() == endpoint
                    )
                    np.testing.assert_array_equal(raw.mean(0), a["mean"])
                    np.testing.assert_array_equal(raw.std(0), a["sd"])
                    old, fresh = draws(a, spec, variant, seed)
                    for step, sample in [
                        (750, a["draws_750"]),
                        (1500, a["draws_1500"]),
                        (3000, old),
                        ("fresh", fresh),
                    ]:
                        fake = sample.astype(float) * a["sd"] + a["mean"]
                        category = np.clip(np.rint(fake[:, 0]), 0, 3)
                        X = np.vstack([z, (design(category) - mu) / sd])
                        Y = np.r_[y, fake[:, 1] >= 0.5]
                        weights = np.r_[
                            np.full(len(y), 0.5),
                            np.full(len(fake), len(y) / (2 * len(fake))),
                        ]
                        prob = (
                            LogisticRegression(C=1)
                            .fit(X, Y, sample_weight=weights)
                            .predict_proba(target)[:, 1]
                        )
                        steps.setdefault(step, []).append(prob)
            for step, probs in steps.items():
                predictions[f"{variant}_{step}"] = np.mean(probs, axis=0)
        for method, prob in predictions.items():
            rows.extend(zip([endpoint] * 4, [method] * 4, DOSES, prob, strict=True))
    save(
        "forecasts.csv",
        pd.DataFrame(rows, columns=["endpoint", "method", "dose", "risk"]),
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    forecast(a.cache, a.write)

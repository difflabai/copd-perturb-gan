"""Freeze delayed-stability risk for Kameda admissions from baseline data alone."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from cohort import (
    BINARY,
    FEATURES,
    GROUPS,
    HERE,
    cohort,
    endpoints,
    sample,
    save,
    source,
)
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(HERE.parent / "exertional_oxygen"))
from redraw import SPEC_FILE, draws


def severity(frame):
    factors = [frame.age.ge(65), frame.bun.gt(19), frame.rr.ge(30), frame.ams.eq(1)]
    return np.column_stack(factors).sum(axis=1, keepdims=True)


def decode(draw, archive, raw):
    values = np.clip(
        draw.astype(float) * archive["sd"] + archive["mean"], raw.min(0), raw.max(0)
    )
    for name in BINARY:
        j = FEATURES.index(name)
        low, high = raw[:, j].min(), raw[:, j].max()
        values[:, j] = np.where(values[:, j] >= (high + low) / 2, high, low)
    return values


def logistic(x, y, test, weights=None):
    model = LogisticRegression(C=1, max_iter=500, tol=1e-9)
    model.fit(x, y, sample_weight=weights)
    return model.predict_proba(test)[:, 1]


def predict(dev, held):
    spec = json.loads(SPEC_FILE.read_bytes())
    raw = dev[FEATURES].to_numpy(float)
    y = dev.delayed.to_numpy(int)
    scale = StandardScaler().fit(raw)
    x = scale.transform(raw)
    test = scale.transform(held[FEATURES].to_numpy(float))
    out = pd.DataFrame(
        {
            "id": held.id.to_numpy(),
            "constant": y.mean(),
            "severity": logistic(severity(dev), y, severity(held)),
            "logistic": logistic(x, y, test),
        }
    )
    for variant in spec["variants"]:
        forecasts = {}
        for seed in spec["seeds"]:
            samples = {}
            for group in GROUPS:
                data, digest = sample(dev, group)
                with np.load(
                    HERE / "weights" / f"{group}-{variant}-{seed}.npz"
                ) as archive:
                    assert digest == archive["input_sha256"].item()
                    final, fresh = draws(archive, spec, variant, seed)
                    for step, draw in [
                        (750, archive["draws_750"]),
                        (1500, archive["draws_1500"]),
                        (3000, final),
                        ("fresh", fresh),
                    ]:
                        samples.setdefault(step, []).append(
                            scale.transform(decode(draw, archive, data))
                        )
            for step, (early, delayed) in samples.items():
                X = np.vstack([x, early, delayed])
                Y = np.r_[y, np.zeros(len(early)), np.ones(len(delayed))]
                weights = (
                    0.5
                    * np.r_[
                        np.ones(len(x)),
                        np.full(len(early), (y == 0).sum() / len(early)),
                        np.full(len(delayed), y.sum() / len(delayed)),
                    ]
                )
                assert np.isclose(weights.sum(), len(dev)) and np.isclose(
                    weights @ Y, y.sum()
                )
                forecasts.setdefault(step, []).append(logistic(X, Y, test, weights))
        for step, per_seed in forecasts.items():
            out[f"{variant}_{step}"] = np.mean(per_seed, axis=0)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(1)
    path = source(args.cache)
    base = cohort(path)
    dev = endpoints(path, base, development_only=True)
    save(predict(dev, base.loc[base.hospital.eq(1)]), "forecasts.csv", args.write)

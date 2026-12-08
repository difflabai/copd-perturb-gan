"""Predict volume changes and ratio reversals from the earlier surveys only."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, Ridge

from fit_spiro import SPEC_FILE
from spirometry import FEATURES, HERE, cohort, table, training

sys.path.insert(0, str(HERE.parent / "exertional_oxygen"))
from forecast_walks import allocate

PRIMARY = "primary_3000"
SIMPLE_PROB = [
    "empirical_changes",
    "neighbors20",
    "ridge_residuals",
    "logistic",
    "training_rate",
]
METRICS = ["prob_cross", "fev1_gain_ml", "fvc_gain_ml", "invalid_mass"]


def archive(v, s):
    return HERE / "weights" / f"development-{v}-{s}.npz"


def readout(base, changes, weights):
    post = base + changes
    valid = (post[:, 0] > 0) & (post[:, 1] > 0) & (post[:, 0] <= post[:, 1])
    valid_mass = weights[valid].sum()
    if valid_mass <= 0:
        raise ValueError("No physically valid draw for target")
    w = weights[valid] / valid_mass
    a, b = post[valid].T
    return [
        w @ (10 * a >= 7 * b),
        *(w @ changes[valid]),
        (weights[~valid].sum() / weights.sum()),
    ]


def local(bases, samples, changes, targets, count):
    rows = []
    for base, q in zip(bases, targets, strict=True):
        w = allocate(-np.square(samples - q).sum(axis=1), count)
        use = w > 0
        rows.append(readout(base, changes[use], w[use]))
    return np.asarray(rows)


def generated(a, draw, x, bases):
    k = len(FEATURES)
    changes = draw[:, k:].astype(float) * a["sd"][k:] + a["mean"][k:]
    targets = (x - a["mean"][:k]) / a["sd"][:k]
    return local(bases, draw[:, :k].astype(float), changes, targets, 128)


def baseline_only(p):
    return np.column_stack([p, np.full((len(p), 3), np.nan)])


def inputs(cache):
    d, raw, digest = training(cache)
    held = cohort(cache, "G")
    x = held[FEATURES].fillna(d[FEATURES].median()).to_numpy(float)
    bases = held[["SPXNFEV1", "SPXNFVC"]].to_numpy(float)
    return d, raw, digest, held, x, bases


def forecast(cache, write):
    d, raw, digest, held, x, bases = inputs(cache)
    k = len(FEATURES)
    features, changes = raw[:, :k], raw[:, k:]
    mean, sd = features.mean(0), features.std(0)
    z, q = (features - mean) / sd, (x - mean) / sd
    y = d.crossed.to_numpy(dtype=bool)
    ridge = Ridge(alpha=1).fit(z, changes)
    residuals = changes - ridge.predict(z)
    ones = np.ones(len(d))
    scores = {
        "empirical_changes": np.asarray([readout(b, changes, ones) for b in bases]),
        "neighbors20": local(bases, z, changes, q, 20),
        "ridge_residuals": np.asarray(
            [
                readout(b, p + residuals, ones)
                for b, p in zip(bases, ridge.predict(q), strict=True)
            ]
        ),
        "logistic": baseline_only(
            LogisticRegression().fit(z, y).predict_proba(q)[:, 1]
        ),
        "training_rate": baseline_only(np.full(len(held), y.mean())),
    }
    spec = json.loads(SPEC_FILE.read_bytes())
    for variant in spec["variants"]:
        steps = {step: [] for step in (750, 1500, 3000)}
        for seed in spec["seeds"]:
            with np.load(archive(variant, seed)) as a:
                assert a["input_sha256"].item() == digest
                for step, lst in steps.items():
                    lst.append(generated(a, a[f"draws_{step}"], x, bases))
        for step, lst in steps.items():
            scores[f"{variant}_{step}"] = np.mean(lst, axis=0)
    rows = []
    for name, score in scores.items():
        f = pd.DataFrame(score, columns=METRICS, index=held.index)
        rows.append(f.assign(method=name, priority_score=f.prob_cross))
    for name, s in {
        "ratio": held.ratio,
        "volume_gap": 10 * held.SPXNFEV1 - 7 * held.SPXNFVC,
    }.items():
        f = pd.DataFrame(np.nan, index=held.index, columns=METRICS)
        rows.append(f.assign(method=name, priority_score=s))
    result = pd.concat(rows)
    result["priority_all_90"] = result.groupby(
        "method", sort=False
    ).priority_score.transform(lambda s: allocate(s, len(s) // 3))
    table(result.reset_index(), "forecasts.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    forecast(a.cache, a.write)

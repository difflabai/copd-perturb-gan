"""Forecast each repeat nadir and allocate the same number of monitoring slots."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from fit_walks import SPEC_FILE
from sklearn.linear_model import LogisticRegression, Ridge
from walk_data import FEATURES, HERE, people, save, training

PRIMARY = "primary_3000"
SIMPLE = [
    "uniform",
    "end",
    "fall",
    "fev1",
    "ridge",
    "logistic",
    "real_neighbors",
    "training_mean",
]
STEPS = (750, 1500, 3000)


def allocate(score, k):
    v = np.round(np.asarray(score, float), 12)
    edge = np.partition(v, -k)[-k]
    high, ties = v > edge, v == edge
    return high + ties * ((k - high.sum()) / ties.sum())


def nearest(samples, observed, targets, k):
    rows = []
    for target in targets:
        w = allocate(-np.square(samples - target).sum(axis=1), k) / k
        rows.append([w @ observed, w @ (observed <= 88)])
    return np.asarray(rows)


def generated(a, draw, x):
    points = (x - a["mean"][:3]) / a["sd"][:3]
    y = draw[:, 3].astype(float) * a["sd"][3] + a["mean"][3]
    return nearest(draw[:, :3].astype(float), y, points, 128)


def predictions(cache):
    d = people(cache)
    spec = json.loads(SPEC_FILE.read_bytes())
    rows = []
    for fold in range(4):
        raw, digest = training(d, fold)
        held = d[(d.fold == fold) | (d.oxygen == 1)]
        x = held[FEATURES].to_numpy(float)
        train, y = raw[:, :3], raw[:, 3]
        mean, sd = train.mean(axis=0), train.std(axis=0)
        z = (train - mean) / sd
        t = (x - mean) / sd
        ridge = Ridge(alpha=1).fit(z, y).predict(t)
        risk = LogisticRegression().fit(z, y <= 88).predict_proba(t)[:, 1]
        loc = nearest(z, y, t, 5)
        unknown = np.full(len(x), np.nan)
        preds = {
            "uniform": (unknown, unknown, np.zeros(len(x))),
            "end": (x[:, 1], unknown, -x[:, 1]),
            "fall": (unknown, unknown, x[:, 0] - x[:, 1]),
            "fev1": (unknown, unknown, -x[:, 2]),
            "ridge": (ridge, unknown, -ridge),
            "logistic": (unknown, risk, risk),
            "real_neighbors": (loc[:, 0], loc[:, 1], loc[:, 1]),
            "training_mean": (
                np.full(len(x), y.mean()),
                np.full(len(x), (y <= 88).mean()),
                np.full(len(x), (y <= 88).mean()),
            ),
            "prior_trace": (held.first_nadir, unknown, -held.first_nadir),
        }
        for v in spec["variants"]:
            by = {step: [] for step in STEPS}
            for seed in spec["seeds"]:
                with np.load(HERE / "weights" / f"fold{fold}-{v}-{seed}.npz") as a:
                    assert a["input_sha256"].item() == digest
                    for step, arr in by.items():
                        arr.append(generated(a, a[f"draws_{step}"], x))
            for step, arr in by.items():
                pred = np.mean(arr, axis=0)
                preds[f"{v}_{step}"] = (pred[:, 0], pred[:, 1], pred[:, 1])
        for m, (nadir, prob, rank) in preds.items():
            rows.append(
                pd.DataFrame(
                    {
                        "id": held.index,
                        "oxygen": held.oxygen.to_numpy(),
                        "method": m,
                        "pred_nadir": nadir,
                        "risk": prob,
                        "score": rank,
                    }
                )
            )
    f = pd.concat(rows).groupby(["id", "oxygen", "method"], as_index=False).mean()
    f["review"] = f.groupby(["oxygen", "method"]).score.transform(
        lambda x: allocate(x, len(x) // 2)
    )
    return f


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    save(predictions(a.cache), "forecasts.csv", a.write)

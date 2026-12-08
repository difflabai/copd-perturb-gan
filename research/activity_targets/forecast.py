"""Forecast held participants' activity gains and freeze the order of progress reviews."""

import argparse
import json

import numpy as np
import pandas as pd
from fit_targets import SPEC_FILE, data
from sklearn.linear_model import LogisticRegression, Ridge
from source import HERE, design, save

STEPS = (750, 1500, 3000)
SIMPLE = (
    "uniform",
    "lower_baseline",
    "persistence",
    "literal_target",
    "training_mean",
    "nearest3",
    "regression",
)
PRIMARY = "primary_3000"


def allocate(scores, k):
    s = np.round(np.asarray(scores, dtype=float), 12)
    edge = np.partition(s, len(s) - k)[-k]
    above, at = s > edge, s == edge
    return above.astype(float) + at * (k - above.sum()) / at.sum()


def nearest(sx, sy, x, k):
    results = []
    for target in x:
        w = allocate(-np.square(sx - target).sum(axis=1), k) / k
        results.append([w @ sy, w @ (sy < 600)])
    return np.array(results)


def readout(a, draws, x):
    tx = (x - a["mean"][:2]) / a["sd"][:2]
    sy = draws[:, 2].astype(float) * a["sd"][2] + a["mean"][2]
    return nearest(draws[:, :2].astype(float), sy, tx, 128)


def run():
    d = design()
    spec = json.loads(SPEC_FILE.read_bytes())
    rows = []
    for fold in range(4):
        train, raw, digest = data(fold)
        held = d[d.fold == fold]
        assert not train.index.intersection(held.index).size
        x = held[["steps_pre", "gap"]].to_numpy(float)
        n = len(x)
        mean = raw[:, :2].mean(0)
        sd = raw[:, :2].std(0)
        tx = (x - mean) / sd
        sx = (raw[:, :2] - mean) / sd
        sy = raw[:, 2]
        events = sy < 600
        m, r = nearest(sx, sy, tx, 3).T
        logit = (
            LogisticRegression(C=1).fit(sx, events).predict_proba(tx)[:, 1]
            if len(set(events)) == 2
            else np.full(n, events.mean())
        )
        predictions = {
            "uniform": (np.full(n, np.nan), np.full(n, np.nan), np.zeros(n)),
            "lower_baseline": (np.full(n, np.nan), np.full(n, np.nan), -x[:, 0]),
            "persistence": (np.zeros(n), np.ones(n), np.ones(n)),
            "literal_target": (x[:, 1], (x[:, 1] < 600).astype(float), -x[:, 1]),
            "training_mean": (
                np.full(n, sy.mean()),
                np.full(n, events.mean()),
                np.full(n, events.mean()),
            ),
            "nearest3": (m, r, r),
            "regression": (Ridge(alpha=1).fit(sx, sy).predict(tx), logit, logit),
        }
        for variant in spec["variants"]:
            values = {step: [] for step in STEPS}
            for seed in spec["seeds"]:
                with np.load(
                    HERE / "weights" / f"fold{fold}-{variant}-{seed}.npz"
                ) as a:
                    assert a["input_sha256"].item() == digest
                    for step in STEPS:
                        values[step].append(readout(a, a[f"draws_{step}"], x))
            for step, y in values.items():
                m, r = np.mean(y, axis=0).T
                predictions[f"{variant}_{step}"] = (m, r, r)
        for method, (m, r, rank) in predictions.items():
            rows.append(
                pd.DataFrame(
                    {
                        "id": held.index,
                        "fold": fold,
                        "method": method,
                        "predicted_gain": m,
                        "risk": r,
                        "rank_score": rank,
                    }
                )
            )
    result = pd.concat(rows, ignore_index=True)
    result["review"] = result.groupby("method").rank_score.transform(
        lambda s: allocate(s, len(s) // 3)
    )
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    save(run(), "forecasts.csv", p.parse_args().write)

"""Freeze case-level change and joint-response forecasts and a trial-profile forecast."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from feno_data import FEATURES, HERE, OUTCOMES, people, table, training
from fit_feno import SPEC_FILE
from sklearn.linear_model import LogisticRegression, Ridge

sys.path.append(str(HERE.parent / "exertional_oxygen"))
from forecast_walks import allocate

PROFILE = np.array([37.0, 1.53, 4.0])
PRIMARY = "primary_3000"


def local(x, gains, positive, raw_targets, k):
    rows = []
    for target in raw_targets:
        w = allocate(-np.square(x - target).sum(axis=1), k) / k
        rows.append([*(w @ gains), w @ positive])
    return np.array(rows)


def generated(a, draws, x):
    means, sd = a["mean"], a["sd"]
    gains = draws[:, 3:].astype(float) * sd[3:] + means[3:]
    return local(
        draws[:, :3],
        gains,
        (gains[:, 0] >= 0.1) & (gains[:, 1] >= 2),
        (x - means[:3]) / sd[:3],
        128,
    )


def archive(fold, variant, seed):
    return HERE / "weights" / f"fold{fold}-{variant}-{seed}.npz"


def predict(cache, write):
    d = people(cache)
    spec = json.loads(SPEC_FILE.read_bytes())
    rows = []
    for fold in range(4):
        held = d.loc[d.fold == fold, FEATURES]
        arr, digest = training(d, fold)
        x, y = arr[:, :3], arr[:, 3:]
        joint = (y[:, 0] >= 0.1) & (y[:, 1] >= 2)
        q = np.vstack([held.to_numpy(), PROFILE])
        mean, sd = x.mean(0), x.std(0)
        z, targets = (x - mean) / sd, (q - mean) / sd
        ridge = Ridge(alpha=1).fit(z, y).predict(targets)
        logistic = (
            LogisticRegression().fit(z, joint).predict_proba(targets)[:, 1]
            if len(np.unique(joint)) > 1
            else np.full(len(q), joint.mean())
        )
        scores = {
            "mean": np.tile([*y.mean(0), joint.mean()], (len(q), 1)),
            "nearest5": local(z, y, joint, targets, 5),
            "ridge_logistic": np.column_stack([ridge, logistic]),
            "unchanged": np.zeros((len(q), 3)),
        }
        for variant in spec["variants"]:
            runs = {step: [] for step in [750, 1500, 3000]}
            for seed in spec["seeds"]:
                with np.load(archive(fold, variant, seed)) as a:
                    assert a["input_sha256"].item() == digest
                    for step, forecasts in runs.items():
                        forecasts.append(generated(a, a[f"draws_{step}"], q))
            for step, forecasts in runs.items():
                scores[f"{variant}_{step}"] = np.mean(forecasts, axis=0)
        for method, score in scores.items():
            rows.append(
                pd.DataFrame(
                    {
                        "case": list(held.index) + [0],
                        "training_fold": fold,
                        "method": method,
                        "litre_gain": score[:, 0],
                        "cat_gain": score[:, 1],
                        "prob_joint": score[:, 2],
                    }
                )
            )
    f = pd.concat(rows)
    table(f[f.case != 0], "forecasts.csv", write)
    table(
        f[f.case == 0]
        .groupby("method", as_index=False)[OUTCOMES + ["prob_joint"]]
        .mean(),
        "su_profile_forecasts.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    predict(a.cache, a.write)

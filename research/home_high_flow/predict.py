"""Predict hospital admission under each randomized assignment before opening held outcomes."""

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


def augmented(real, fake, target):
    x, y = real[:, :-1], real[:, -1]
    n = len(real)
    synth = np.clip(fake[:, :-1], x.min(0), x.max(0))
    design = (np.vstack([x, synth]) - x.mean(0)) / x.std(0)
    responses = np.r_[y, fake[:, -1] >= 0.5]
    weights = np.r_[np.full(n, 0.5), np.full(len(fake), n / (2 * len(fake)))]
    return (
        LogisticRegression(C=1)
        .fit(design, responses, sample_weight=weights)
        .predict_proba(target)[:, 1]
    )


def forecast(cache, write):
    torch.set_num_threads(1)
    dev, held = patients(cache, "training"), patients(cache, "baseline")
    assert len(held) == len(dev) == 100 and set(held.id).isdisjoint(dev.id)
    spec = json.loads(SPEC_FILE.read_bytes())
    models = {}
    for arm in ARMS:
        real, digest = inputs(dev.loc[dev.arm.eq(arm)])
        x, y = real[:, :-1], real[:, -1]
        x_test = held[FEATURES].to_numpy(float)
        target = (x_test - x.mean(0)) / x.std(0)
        logistic = LogisticRegression(C=1).fit((x - x.mean(0)) / x.std(0), y)
        prob = {
            "arm_rate": np.full(len(held), y.mean()),
            "logistic": logistic.predict_proba(target)[:, 1],
        }
        rates = []
        for prior in [False, True]:
            subset = y[(x[:, 0] > 0) == prior]
            rates.append((1 + subset.sum()) / (2 + len(subset)))
        prob["stratum"] = np.where(x_test[:, 0] > 0, rates[1], rates[0])
        for variant in spec["variants"]:
            by_step = {}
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
                        fake = sample.astype(float) * a["sd"] + a["mean"]
                        by_step.setdefault(step, []).append(
                            augmented(real, fake, target)
                        )
            prob.update(
                {f"{variant}_{step}": np.mean(v, axis=0) for step, v in by_step.items()}
            )
        for method, risk in prob.items():
            assert np.all((0 <= risk) & (risk <= 1))
            models.setdefault(method, held[["id"]].copy())[arm] = risk
    frames = []
    for method, frame in models.items():
        frame["offer"] = allocate(frame.LTOT - frame.HF, 30)
        frames.append(frame.assign(method=method))
    for method, column in [
        ("prior_admissions", "prior_admissions"),
        ("prior_days", "prior_days"),
    ]:
        frames.append(
            held[["id"]].assign(offer=allocate(held[column], 30), method=method)
        )
    result = pd.concat(frames, ignore_index=True)
    np.testing.assert_allclose(result.groupby("method").offer.sum(), 30)
    save(result, "forecasts.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    forecast(a.cache, a.write)

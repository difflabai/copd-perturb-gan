"""Freeze lung-healthy-to-COPD forecasts and baseline-only trial invitations."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.linear_model import Ridge

from data import HERE, X, inputs, measurements, save

sys.path.insert(0, str(HERE.parent / "exertional_oxygen"))
from redraw import SPEC_FILE, draws


def ridge(raw, weights, mean, sd, target):
    model = Ridge(alpha=1).fit(
        (raw[:, :-1] - mean) / sd, raw[:, -1], sample_weight=weights
    )
    return model.predict((target - mean) / sd)


def select(scores, ids):
    tie = ids.map(lambda i: hashlib.sha256(f"ICON-frozen-{i}".encode()).hexdigest())
    order = pd.DataFrame({"score": scores, "tie": tie}).sort_values(
        ["score", "tie"], ascending=[False, True]
    )
    return ids.index.isin(order.head(len(ids) // 2).index).astype(int)


def predict(cache, write):
    torch.set_num_threads(1)
    h = measurements(cache, "COPD", ("baseline",)).reset_index(drop=True)
    assert len(h) == 37 and h.id.is_unique
    target = h[X].to_numpy()
    out = h[["id", "CXCL8"]].rename(columns={"CXCL8": "baseline"}).copy()
    spec = json.loads(SPEC_FILE.read_bytes())
    support = []
    for arm in ["NR", "Placebo"]:
        raw, digest = inputs(cache, arm)
        mean, sd = raw[:, :-1].mean(0), raw[:, :-1].std(0)
        pred = {
            "carry": h.CXCL8.to_numpy(),
            "mean": np.full(len(h), raw[:, -1].mean()),
            "ridge": ridge(raw, None, mean, sd, target),
        }
        for j, feature in enumerate(X):
            lo, hi = raw[:, j].min(), raw[:, j].max()
            support.append(
                {
                    "source_arm": arm,
                    "feature": feature,
                    "min": lo,
                    "max": hi,
                    "copd_below": (target[:, j] < lo).sum(),
                    "copd_above": (target[:, j] > hi).sum(),
                }
            )
        for variant in spec["variants"]:
            ensemble = {}
            for seed in spec["seeds"]:
                with np.load(HERE / "weights" / f"{arm}-{variant}-{seed}.npz") as a:
                    assert a["input_sha256"].item() == digest and a["arm"].item() == arm
                    np.testing.assert_array_equal(a["mean"], raw.mean(0))
                    np.testing.assert_array_equal(a["sd"], raw.std(0))
                    old, fresh = draws(a, spec, variant, seed)
                    for step, sample in [
                        (750, a["draws_750"]),
                        (1500, a["draws_1500"]),
                        (3000, old),
                        ("fresh", fresh),
                    ]:
                        gen = np.clip(
                            sample.astype(float) * a["sd"] + a["mean"],
                            raw.min(0),
                            raw.max(0),
                        )
                        weights = np.r_[
                            np.full(len(raw), 0.5),
                            np.full(len(gen), len(raw) / (2 * len(gen))),
                        ]
                        est = ridge(np.vstack([raw, gen]), weights, mean, sd, target)
                        ensemble.setdefault(step, []).append(est)
            for step, estimates in ensemble.items():
                pred[variant + "_" + str(step)] = np.mean(estimates, axis=0)
        for method, est in pred.items():
            out[method + "_" + arm] = est
    for method in pred:
        if method not in ("carry", "mean"):
            out["invite_" + method] = select(
                out[method + "_Placebo"] - out[method + "_NR"], h.id
            )
    out["invite_high_baseline"] = select(h.CXCL8, h.id)
    save(out, "forecasts", write)
    save(pd.DataFrame(support), "support", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    predict(a.cache, a.write)

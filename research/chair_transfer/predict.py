"""Freeze chair recommendations and paired outcome forecasts before scoring."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from chairs import HERE, X, Y, baseline, inputs, save
from sklearn.linear_model import Ridge

sys.path.insert(0, str(HERE.parent / "exertional_oxygen"))
from redraw import SPEC_FILE, draws


def ridge(raw, weights, mean, sd, target):
    z = (raw[:, : len(X)] - mean) / sd
    return (
        Ridge(alpha=1).fit(z, raw[:, len(X) :], sample_weight=weights).predict(target)
    )


def forecast(cache, write):
    d = baseline(cache)
    h = d[d.held].sort_values("record_id")
    raw, digest = inputs(cache)
    n = len(raw)
    mu = raw[:, : len(X)].mean(0)
    sd = raw[:, : len(X)].std(0)
    target = (h[X].to_numpy() - mu) / sd
    out = {
        "zero": np.zeros((len(h), len(Y))),
        "mean": np.tile(raw[:, len(X) :].mean(0), (len(h), 1)),
        "ridge": ridge(raw, np.ones(n), mu, sd, target),
    }
    torch.set_num_threads(1)
    spec = json.loads(SPEC_FILE.read_bytes())
    for variant in spec["variants"]:
        steps = {}
        for seed in spec["seeds"]:
            with np.load(HERE / "weights" / f"chair-{variant}-{seed}.npz") as a:
                assert a["input_sha256"].item() == digest and a["arm"].item() == "chair"
                np.testing.assert_array_equal(raw.mean(0), a["mean"])
                np.testing.assert_array_equal(raw.std(0), a["sd"])
                old, new = draws(a, spec, variant, seed)
                for step, draw in [
                    (750, a["draws_750"]),
                    (1500, a["draws_1500"]),
                    (3000, old),
                    ("fresh", new),
                ]:
                    gen = np.clip(
                        draw.astype(float) * a["sd"] + a["mean"], raw.min(0), raw.max(0)
                    )
                    frame = np.vstack((raw, gen))
                    weights = np.r_[
                        np.full(n, 0.5), np.full(len(gen), n / (2 * len(gen)))
                    ]
                    steps.setdefault(step, []).append(
                        ridge(frame, weights, mu, sd, target)
                    )
        out.update(
            {f"{variant}_{key}": np.mean(arr, axis=0) for key, arr in steps.items()}
        )
    frames = []
    for name, est in out.items():
        q = pd.DataFrame(est, columns=Y)
        q["record_id"] = h.record_id.to_numpy()
        q["method"] = name
        q["choose_adjusted"] = q.reps.gt(0.5).astype(int)
        frames.append(q)
    f = pd.concat(frames, ignore_index=True)
    save(f, "forecasts", write)
    print(
        "Held people",
        len(h),
        "primary adjusted choices",
        int(f.loc[f.method.eq("primary_3000"), "choose_adjusted"].sum()),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    forecast(a.cache, a.write)

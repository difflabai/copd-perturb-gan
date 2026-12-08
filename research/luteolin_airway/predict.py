"""Infer open wound area in every field with models trained on vehicle images alone."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from fields import (
    CONDITIONS,
    HERE,
    HOURS,
    STEP,
    digest,
    features,
    field,
    source,
    table,
    training,
)
from fit_images import SPEC_FILE
from scipy.ndimage import uniform_filter1d
from scipy.spatial import cKDTree
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(HERE.parent / "exertional_oxygen"))
from redraw import draws


def spans(scores):
    # Half-open boundaries on the prediction grid. Maximize interval sum with
    # at least one location in the central third. Empty rows have zero area.
    smooth = uniform_filter1d(scores, 5, axis=1, mode="nearest")
    boundaries = []
    for row in smooth:
        n = len(row)
        cumulative = np.r_[0, np.cumsum(row)]
        ends = np.arange(n // 3 + 1, n + 1)
        allowed = np.minimum(ends - 1, 2 * n // 3 - 1)
        minima = np.minimum.accumulate(cumulative)
        values = cumulative[ends] - minima[allowed]
        k = values.argmax()
        if values[k] > 0:
            left = cumulative[: allowed[k] + 1].argmin()
            boundaries.append((left, ends[k]))
        else:
            boundaries.append((0, 0))
    return np.asarray(boundaries) * STEP


def estimate(cache, write):
    torch.set_num_threads(1)
    im = source(cache, 2)
    data = training(im)
    train = np.concatenate([data["open"], data["covered"]])
    labels = np.repeat([1, 0], [len(data["open"]), len(data["covered"])])
    scaler = StandardScaler().fit(train)
    logistic = LogisticRegression(C=1).fit(scaler.transform(train), labels)
    ms = (np.median(data["open"][:, 2]) + np.median(data["covered"][:, 2])) / 2
    assert np.median(data["open"][:, 2]) < np.median(data["covered"][:, 2])
    frame = [(c, h) for c in CONDITIONS for h in HOURS]
    stack = np.stack(
        [
            features(field(im, c, h))[STEP // 2 :: STEP, STEP // 2 :: STEP]
            for c, h in frame
        ]
    )
    query = stack.reshape(-1, stack.shape[-1])
    z = scaler.transform(query)
    scores = {
        "logistic": 2 * logistic.predict_proba(z)[:, 1] - 1,
        "texture": np.tanh(ms - query[:, 2]),
    }
    spec = json.loads(SPEC_FILE.read_bytes())
    for variant in spec["variants"]:
        distances = {}
        for kind in ("open", "covered"):
            bag = {}
            for seed in spec["seeds"]:
                with np.load(HERE / "weights" / f"{kind}-{variant}-{seed}.npz") as a:
                    assert a["input_sha256"].item() == digest(kind, data[kind])
                    np.testing.assert_array_equal(a["mean"], data[kind].mean(axis=0))
                    old, new = draws(a, spec, variant, seed)
                    for name, sample in [
                        ("750", a["draws_750"]),
                        ("1500", a["draws_1500"]),
                        ("3000", old),
                        ("fresh", new),
                    ]:
                        synthetic = sample.astype(float) * a["sd"] + a["mean"]
                        tree = cKDTree(scaler.transform(synthetic))
                        distance = tree.query(z, k=16)[0]
                        bag.setdefault(name, []).append(np.mean(distance**2, axis=1))
            distances[kind] = {name: np.mean(ds, axis=0) for name, ds in bag.items()}
        for name, opened in distances["open"].items():
            covered = distances["covered"][name]
            scores[f"{variant}_{name}"] = (covered - opened) / np.maximum(
                covered + opened, 1e-12
            )
    masks = []
    areas = []
    for method, s in scores.items():
        for (condition, hour), field_scores in zip(frame, s.reshape(stack.shape[:-1])):
            edges = spans(field_scores)
            for y, (l, r) in enumerate(edges):
                masks.append(
                    {
                        "method": method,
                        "condition": condition,
                        "hour": hour,
                        "y": int(y * STEP + STEP // 2),
                        "left": l,
                        "right": r,
                    }
                )
            areas.append(
                {
                    "method": method,
                    "condition": condition,
                    "hour": hour,
                    "open_pixels": int((edges[:, 1] - edges[:, 0]).sum() * STEP),
                }
            )
    values = pd.DataFrame(areas)
    baseline = values.query("hour==0")[["method", "condition", "open_pixels"]].rename(
        columns={"open_pixels": "baseline"}
    )
    values = values.merge(baseline, on=["method", "condition"], validate="many_to_one")
    assert (values.baseline > 0).all()
    values["remaining_pct"] = 100 * values.open_pixels / values.baseline
    table("areas.csv", values, write)
    table("boundaries.csv", masks, write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    estimate(a.cache, a.write)

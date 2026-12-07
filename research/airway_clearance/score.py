"""Score each participant using predictions from the other three folds."""

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

import numpy as np
from fit import cat_group
from sklearn.linear_model import LogisticRegression, QuantileRegressor

ROOT = Path(__file__).resolve().parent
METHODS = (
    "pooled",
    "empirical_bin",
    "shrunk_bin",
    "continuous_cat",
    "primary",
    "challenger",
)


def shrunk_estimate(local, pooled):
    values = np.concatenate([local, pooled])
    weights = np.concatenate(
        [np.ones(len(local)), np.full(len(pooled), 5 / len(pooled))]
    )
    order = np.argsort(values)
    cumulative = np.cumsum(weights[order])
    middle = weights.sum() / 2
    i = np.flatnonzero(cumulative >= middle - 1e-10)[0]
    q = values[order[i]]
    if np.isclose(cumulative[i], middle, atol=1e-10, rtol=0):
        q = (q + values[order[i + 1]]) / 2
    return np.average(values >= 1.3, weights=weights), q


def forecast(rows, fold):
    train = rows[rows["fold"] != fold]
    test = rows[rows["fold"] == fold]
    cat = train["cat_change"]
    y = train["lcq_change"]
    groups, future = cat_group(cat), cat_group(test["cat_change"])
    x = (cat - cat.mean())[:, None] / cat.std()
    z = (test["cat_change"] - cat.mean())[:, None] / cat.std()
    predictions = {name: np.empty((len(test), 2)) for name in METHODS}
    predictions["pooled"][:] = [(y >= 1.3).mean(), np.median(y)]
    for g in range(3):
        local = y[groups == g]
        predictions["empirical_bin"][future == g] = [
            (local >= 1.3).mean(),
            np.median(local),
        ]
        predictions["shrunk_bin"][future == g] = shrunk_estimate(local, y)
    predictions["continuous_cat"][:, 0] = (
        LogisticRegression(C=1).fit(x, y >= 1.3).predict_proba(z)[:, 1]
    )
    predictions["continuous_cat"][:, 1] = (
        QuantileRegressor(quantile=0.5, alpha=0, solver="highs").fit(x, y).predict(z)
    )
    for variant in ("primary", "challenger"):
        draws = []
        for seed in (22, 251):
            with np.load(ROOT / "weights" / f"fold{fold}-{variant}-{seed}.npz") as w:
                np.testing.assert_array_equal(w["training_markers"], train["marker"])
                assert (
                    str(w["train_sha256"])
                    == hashlib.sha256(train.tobytes()).hexdigest()
                )
                np.testing.assert_allclose([w["mean"], w["sd"]], [y.mean(), y.std()])
                draws.append(w["draws"] * w["sd"] + w["mean"])
        ensemble = np.concatenate(draws, axis=1)
        predictions[variant] = np.column_stack(
            [(ensemble >= 1.3).mean(1), np.median(ensemble, axis=1)]
        )[future]
    return predictions


def evaluate():
    rows = np.genfromtxt(ROOT / "changes.csv", names=True, delimiter=",")
    predictions = {k: np.full((len(rows), 2), np.nan) for k in METHODS}
    for fold in range(4):
        for name, pred in forecast(rows, fold).items():
            predictions[name][rows["fold"] == fold] = pred
    scores, losses = {}, {}
    y = rows["lcq_change"]
    for k, p in predictions.items():
        assert np.isfinite(p).all() and np.all((p[:, 0] >= 0) & (p[:, 0] <= 1))
        losses[k] = np.column_stack([(p[:, 0] - (y >= 1.3)) ** 2, abs(p[:, 1] - y)])
        scores[k] = dict(zip(("brier", "mae"), losses[k].mean(0).tolist(), strict=True))
    passing = [
        k
        for k in METHODS[-2:]
        if all(
            scores[k][s] < scores[c][s] for c in METHODS[:-2] for s in ("brier", "mae")
        )
    ]
    idx = np.random.default_rng(44501).integers(0, len(y), (10000, len(y)))
    intervals = {
        k: np.quantile(
            (losses[k] - losses["continuous_cat"])[idx].mean(1), [0.025, 0.975], axis=0
        ).T.tolist()
        for k in METHODS[-2:]
    }
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(
        [
            "marker",
            "fold",
            "lcq_change",
            "cat_change",
            *[k + "_" + m for k in METHODS for m in ("p_response", "median")],
        ]
    )
    for i, r in enumerate(rows):
        w.writerow(
            [
                int(r["marker"]),
                int(r["fold"]),
                r["lcq_change"],
                int(r["cat_change"]),
                *[v for k in METHODS for v in predictions[k][i]],
            ]
        )
    return {
        "n": len(y),
        "metrics": scores,
        "passing": passing,
        "paired_95_difference_vs_continuous_brier_mae": intervals,
    }, out.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    results, predictions = evaluate()
    for filename, content in [
        ("scores.json", json.dumps(results, indent=2, allow_nan=False) + "\n"),
        ("predictions.csv", predictions),
    ]:
        path = ROOT / filename
        if args.write:
            path.write_text(content)
        else:
            assert path.read_text() == content

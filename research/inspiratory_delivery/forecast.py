"""Convert archived summaries and generative samples to frozen randomized contrasts."""

import argparse
import json

import numpy as np
import pandas as pd

from fit import SPEC_FILE, values
from source import ARMS, COUNTS, HERE, table

GRID = (np.arange(400) + 0.5) / 400
STEPS = (750, 1500, 3000)
FRACTIONS = (0.0, 0.75, 1.0)


def weights(fraction):
    n = np.sum([COUNTS[a] for a in ARMS], axis=0) * [1, 1, 1, fraction, 0]
    return n / n.sum()


def readout(draws, mean, sd):
    """Average the 128 nearest generated profiles at each flow/quantile query."""
    response = draws[:, 2].astype(float) * sd[2] + mean[2]
    knots = draws[:, :2].astype(float)
    grid = []
    for b in range(5):
        answers = []
        dx = (knots[:, 0] - (b - mean[0]) / sd[0]) ** 2
        for q in GRID:
            d = dx + (knots[:, 1] - (q - mean[1]) / sd[1]) ** 2
            edge = np.partition(d, 127)[127]
            inside = d < edge
            answers.append(
                (
                    response[inside].sum()
                    + (128 - inside.sum()) * response[d == edge].mean()
                )
                / 128
            )
        grid.append(answers)
    return np.array(grid)


def metrics(grid):
    return grid.mean(axis=1), (grid >= 80).mean(axis=1)


def direct(arm):
    raw, _ = values(arm)
    grids = []
    bounds = []
    for b in range(5):
        q, y = raw[raw[:, 0] == b, 1:].T
        grids.append(np.interp(GRID, q, y))
        # Extremal monotone curves between visible quantiles; descriptive, no sampling coverage.
        mass = np.diff(q)
        bounds.append(
            [mass @ y[:-1], mass @ y[1:], mass @ (y[:-1] >= 80), mass @ (y[1:] >= 80)]
        )
    return np.array(grids), np.array(bounds)


def forecast(write):
    spec = json.loads(SPEC_FILE.read_bytes())
    drugs = {}
    bounds = {}
    detail = []
    for arm in ARMS:
        raw, digest = values(arm)
        direct_grid, bounds[arm] = direct(arm)
        drugs[arm] = {"piecewise": metrics(direct_grid)}
        for variant in spec["variants"]:
            by_step = {step: [] for step in STEPS}
            for seed in spec["seeds"]:
                with np.load(HERE / "weights" / f"{arm}-{variant}-{seed}.npz") as a:
                    assert a["input_sha256"].item() == digest
                    np.testing.assert_allclose(a["mean"], raw.mean(0))
                    for step in STEPS:
                        pred = readout(a[f"draws_{step}"], a["mean"], a["sd"])
                        by_step[step].append(pred)
                        drugs[arm][f"{variant}_{seed}_{step}"] = metrics(pred)
            for step in STEPS:
                drugs[arm][f"{variant}_{step}"] = metrics(
                    np.sort(np.mean(by_step[step], axis=0), axis=1)
                )
        for method, (avg, respond) in drugs[arm].items():
            detail.extend(
                {
                    "arm": arm,
                    "bin": b,
                    "method": method,
                    "mean_ml": avg[b],
                    "response": respond[b],
                }
                for b in range(5)
            )

    table(pd.DataFrame(detail), "bin_forecasts.csv", write)
    rows = []

    def add(method, fraction, metric, tio, rev):
        rows.append(
            {
                "method": method,
                "last_bin_fraction": fraction,
                "metric": metric,
                "tiotropium": tio,
                "revefenacin": rev,
                "difference": rev - tio,
            }
        )

    for f in FRACTIONS:
        w = weights(f)
        for method in drugs[ARMS[0]]:
            for i, metric in enumerate(("mean_ml", "response")):
                add(method, f, metric, *[w @ drugs[a][method][i] for a in ARMS])
    # Table 2 of study 0149. 0128 Table 9 duration drift is applied to the contrast only.
    add("source_severe", 0.75, "mean_ml", 23.2, 72.3)
    add("source_all", 0.75, "mean_ml", 40.9, 57.9)
    rows.append(
        {
            "method": "zero",
            "last_bin_fraction": 0.75,
            "metric": "mean_ml",
            "difference": 0.0,
        }
    )
    duration = ((97.4 - 95.4) - (117.6 - 112.0)) * (85 - 29) / (92 - 29)
    for m in ("source_severe", "primary_3000", "piecewise"):
        v = next(
            r["difference"]
            for r in rows
            if r["method"] == m
            and r["last_bin_fraction"] == 0.75
            and r["metric"] == "mean_ml"
        )
        rows.append(
            {
                "method": m + "_duration",
                "last_bin_fraction": 0.75,
                "metric": "mean_ml",
                "difference": v + duration,
            }
        )
    table(pd.DataFrame(rows), "forecasts.csv", write)
    ranges = []
    for f in FRACTIONS:
        for i, metric in ((0, "mean_ml"), (2, "response")):
            l, u = (weights(f) @ bounds[a][:, i : i + 2] for a in ARMS)
            ranges.append(
                {
                    "last_bin_fraction": f,
                    "metric": metric,
                    "low": u[0] - l[1],
                    "high": u[1] - l[0],
                }
            )
    table(pd.DataFrame(ranges), "quantile_bounds.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    forecast(p.parse_args().write)

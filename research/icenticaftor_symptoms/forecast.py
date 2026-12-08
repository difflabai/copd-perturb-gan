"""Forecast the independent trial at its dose without reading its registry record."""

import argparse
import json

import numpy as np
import pandas as pd

from fit import SPEC_FILE, profiles, projection
from registry import ENDPOINTS, HERE, table

STEPS = (750, 1500, 3000)


def conditional(draws, mean, sd):
    _, axes, original_mean, original_sd = projection()
    coordinates = draws.astype(float) * sd + mean
    restored = (coordinates @ axes) * original_sd + original_mean
    distance = np.abs(restored[:, 0] - np.log(300))
    nearest = np.argsort(distance, kind="stable")[: round(0.05 * len(draws))]
    chosen = restored[nearest]
    return (
        chosen[:, 1:].mean(axis=0),
        np.exp(chosen[:, 0]).min(),
        np.exp(chosen[:, 0]).max(),
    )


def forecast(write):
    raw = profiles()
    doses, y = raw[:, 0], raw[:, 1:]
    trend = np.column_stack([np.ones(len(raw)), doses])
    coef = np.linalg.lstsq(trend, y, rcond=None)[0]
    forecasts = {
        ("source_300", 0): y[-1],
        ("zero", 0): np.zeros(len(ENDPOINTS)),
        ("half_source_300", 0): 0.5 * y[-1],
        ("dose_mean", 0): y.mean(axis=0),
        ("log_dose_line", 0): np.array([1, np.log(300)]) @ coef,
    }
    spec = json.loads(SPEC_FILE.read_bytes())
    detail = []
    for setting in spec["variants"]:
        for step in STEPS:
            seeds = []
            for seed in spec["seeds"]:
                with np.load(HERE / "weights" / f"dose-{setting}-{seed}.npz") as w:
                    point, low, high = conditional(
                        w[f"draws_{step}"], w["mean"], w["sd"]
                    )
                seeds.append(point)
                detail.append(
                    dict(
                        setting=setting,
                        step=step,
                        seed=seed,
                        min_dose=low,
                        max_dose=high,
                        **dict(zip(ENDPOINTS, point)),
                    )
                )
            forecasts[(setting, step)] = np.mean(seeds, axis=0)
    table(pd.DataFrame(detail), "seed_forecasts.csv", write)
    rows = [
        {"method": m, "step": s, "endpoint": e, "forecast": v}
        for (m, s), values in forecasts.items()
        for e, v in zip(ENDPOINTS, values)
    ]
    table(pd.DataFrame(rows), "forecasts.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    forecast(p.parse_args().write)

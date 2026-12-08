"""Diagnose lost response variation and test one exploratory training-only correction."""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from source import ARMS, HERE, development, save, source, split

sys.path.insert(0, str(HERE.parent / "exertional_oxygen"))
from forecast_walks import allocate


def conditional_mean(x, y, target):
    return allocate(-abs(x - target), 128) @ y / 128


def audit(path, write):
    frame = split(path)
    dev = development(path, frame)
    held = frame.loc[frame.split.eq("held")].copy()
    rows = []
    corrected = {}
    for arm in ARMS:
        data = dev.loc[dev.arm.eq(arm)]
        paired = data.dropna(subset=["improvement"])
        y = paired.improvement.to_numpy()
        per_seed = []
        for seed in (22, 251):
            with np.load(HERE / "weights" / f"{arm}-primary-{seed}.npz") as a:
                x, sample = (a["draws_3000"].astype(float) * a["sd"] + a["mean"]).T
            rows.append(
                [
                    arm,
                    seed,
                    len(paired),
                    y.min(),
                    y.max(),
                    y.std(),
                    x.min(),
                    x.max(),
                    sample.min(),
                    sample.max(),
                    sample.std(),
                    np.mean(sample >= 4),
                    held.baseline.between(x.min(), x.max()).sum(),
                    len(held),
                ]
            )
            fitted = np.array([conditional_mean(x, sample, b) for b in paired.baseline])
            # Put the observed training residuals back around the fitted conditional mean.
            residual = y - fitted
            predicted = [
                np.mean(residual + conditional_mean(x, sample, b) >= 4)
                for b in held.baseline
            ]
            per_seed.append(np.array(predicted) * len(y) / len(data))
        corrected[arm] = np.mean(per_seed, axis=0)
    columns = [
        "arm",
        "seed",
        "complete_training",
        "observed_gain_min",
        "observed_gain_max",
        "observed_gain_sd",
        "generated_baseline_min",
        "generated_baseline_max",
        "generated_gain_min",
        "generated_gain_max",
        "generated_gain_sd",
        "generated_response_fraction",
        "held_baselines_in_range",
        "held_n",
    ]
    save(pd.DataFrame(rows, columns=columns), "spread.csv", write)
    held = held.assign(p_active=corrected["active"], p_placebo=corrected["placebo"])
    held["benefit"] = held.p_active - held.p_placebo
    # The diagnostic uses the same capacity and scoring conventions as the frozen rule.
    held["weight"] = allocate(held.benefit, len(held) // 2)
    observed = pd.read_csv(HERE / "observations.csv", usecols=["id", "response"])
    held = held.merge(observed, on="id", validate="one_to_one")
    held["assigned_probability"] = np.where(
        held.arm.eq("active"), held.p_active, held.p_placebo
    )
    held["squared_error"] = np.square(held.assigned_probability - held.response)
    save(held.drop(columns="split"), "residual_check.csv", write)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    audit(source(args.cache), args.write)

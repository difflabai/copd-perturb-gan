"""Freeze maintenance risks and placebo-anchoring coefficients using only METREX/METREO."""

import argparse

import numpy as np

from source import ARM, ROOT, WEEKS, read, save


def forecasts():
    rows = read("development.csv")
    per_study = {}
    for study in ("metrex", "metreo"):
        per_study[study] = np.array(
            [
                [
                    float(r["risk"])
                    for r in rows
                    if r["study"] == study and r["arm"] == arm
                ]
                for arm in ARM
            ]
        )
    mean = np.mean(list(per_study.values()), axis=0)
    preds = {(name, 0, "na", 0): values for name, values in per_study.items()}
    preds["pointwise_mean", 0, "na", 0] = mean
    # The source cumulative hazard divided by the study duration gives its constant hazard.
    avg_h = np.mean([-np.log1p(-v[:, -1]) / 52 for v in per_study.values()], axis=0)
    weeks = np.array(WEEKS)
    preds["constant_hazard", 0, "na", 0] = -np.expm1(-avg_h[:, None] * weeks)
    preds["no_effect", 0, "na", 0] = np.stack([mean[0], mean[0]])
    for var in ("primary", "challenger"):
        for step in (750, 1500, 3000):
            for repeat in (0, 1):
                increments = []
                for seed in (22, 251):
                    with np.load(ROOT / "weights" / f"{var}-{seed}.npz") as state:
                        h = state[f"increment_{step}_{repeat}"]
                    increments.append(h)
                    preds[var, step, str(seed), repeat] = -np.expm1(
                        -h[:, None] * weeks / 8
                    )
                h = np.mean(increments, axis=0)
                preds[var, step, "mean", repeat] = -np.expm1(-h[:, None] * weeks / 8)
    out = []
    for (method, step, seed, repeat), v in preds.items():
        assert np.all((v > 0) & (v < 1))
        ratio = np.log1p(-v[1]) / np.log1p(-v[0])
        for j, week in enumerate(WEEKS):
            out.append(
                {
                    "method": method,
                    "updates": step,
                    "seed": seed,
                    "repeat": repeat,
                    "week": week,
                    "placebo": v[0, j],
                    "mepolizumab": v[1, j],
                    "active_over_placebo_cumhaz": ratio[j],
                }
            )
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    save("locked_forecasts.csv", forecasts(), p.parse_args().write)

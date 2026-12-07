"""Calibrate in Ellerbeck and transport verified quit fractions to SAVE at discharge."""

import argparse
import json
from math import exp, log
from pathlib import Path

import numpy as np
from score import later_quits

ROOT = Path(__file__).resolve().parent


def shifted(rates, offset):
    return np.array([1 / (1 + exp(-(log(p / (1 - p)) + offset))) for p in rates])


def calibrate(rates, counts):
    # The expected number of later quits grows strictly with the intercept.
    weights = counts.sum(axis=1)
    total = counts[:, 0].sum()
    lo, hi = -30.0, 30.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if weights @ shifted(rates, mid) < total:
            lo = mid
        else:
            hi = mid
    fitted = shifted(rates, (lo + hi) / 2)
    assert np.isclose(weights @ fitted, total)
    return fitted


def transfer():
    study = json.loads((ROOT / "observations.json").read_text())
    earlier = json.loads((ROOT / "results.json").read_text())["methods"]
    counts = sum(later_quits(row) for row in study["ellerbeck"].values())
    rates = {
        "carry_forward": [1, 0],
        "ellerbeck_only": counts[:, 0] / counts.sum(axis=1),
    }
    for method in ["primary", "raw"]:
        source = earlier[method]["conditional"]
        rates[method] = source
        rates[method + "_calibrated"] = calibrate(source, counts)
    results = {}
    for method, (verified, other) in rates.items():
        arm_risks, errors = {}, {}
        for arm, row in study["save"].items():
            n, early, late = row["randomized"], row["par26"], row["par52"]
            arm_risks[arm] = (verified * early + other * (n - early)) / n
            errors[arm] = abs(arm_risks[arm] - late / n)
        results[method] = {
            "conditional": [verified, other],
            "week52": arm_risks,
            "absolute_error": errors,
            "mean_error": float(np.mean(list(errors.values()))),
        }
    return results


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    path = ROOT / "discharge.json"
    output = json.dumps(transfer(), indent=2, allow_nan=False) + "\n"
    if args.write:
        path.write_text(output)
    elif path.read_text() != output:
        raise ValueError("Post-discharge forecasts differ")
    print("Verified six fixed predictions in both SAVE arms")

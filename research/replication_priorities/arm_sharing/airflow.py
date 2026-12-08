"""Recover disjoint airflow subgroups at matched week-52 response thresholds."""

import argparse
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from daily_function.evaluate import Z, interval, read, table

COUNTS = ("active_events", "active_n", "placebo_events", "placebo_n")
HIGHER = "FEV1 at least 50%"
LOWER = "FEV1 below 50%"


def effect(counts):
    a, n, c, m = counts
    if not (0 <= a <= n and 0 <= c <= m and n > 0 and m > 0):
        raise ValueError(f"Invalid responder counts {counts}")
    p, q = a / n, c / m
    p_lo, p_hi = interval(p, n)
    q_lo, q_hi = interval(q, m)
    diff = p - q
    return (
        diff,
        diff - math.hypot(p - p_lo, q_hi - q),
        diff + math.hypot(p_hi - p, q - q_lo),
        p * (1 - p) / n + q * (1 - q) / m,
    )


def as_pp(values):
    return [f"{100 * value:.4f}" for value in values]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    measurements = {}
    for row in read(ROOT / "airflow_counts.csv"):
        key = (row["trial"], row["outcome"], row["decrease_threshold"])
        group = measurements.setdefault(key, {})
        if row["population"] in group:
            raise ValueError(f"Duplicate source row for {key}")
        group[row["population"]] = [int(row[field]) for field in COUNTS]
    effects, interactions = [], []
    for key, group in measurements.items():
        full, higher = group["full"], group[HIGHER]
        lower = [f - h for f, h in zip(full, higher, strict=True)]
        high_result, low_result = effect(higher), effect(lower)
        for label, counts, result in (
            (HIGHER, higher, high_result),
            (LOWER, lower, low_result),
        ):
            effects.append([*key, label, *counts, *as_pp(result[:3])])
        diff = low_result[0] - high_result[0]
        margin = Z * math.sqrt(low_result[3] + high_result[3])
        interactions.append([*key, *as_pp([diff, diff - margin, diff + margin])])
    keys = ["trial", "outcome", "decrease_threshold"]
    table(
        ROOT / "airflow_effects.csv",
        [
            *keys,
            "population",
            *COUNTS,
            "risk_difference_pp",
            "lower95_pp",
            "upper95_pp",
        ],
        effects,
        args.write,
    )
    table(
        ROOT / "airflow_interactions.csv",
        [*keys, "lower_minus_higher_risk_difference_pp", "lower95_pp", "upper95_pp"],
        interactions,
        args.write,
    )


if __name__ == "__main__":
    main()

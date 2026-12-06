"""Bound absolute CAT improvement using the published individual percent changes."""

import itertools
import json
import sys
from pathlib import Path
from statistics import stdev

import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "clinical_decision_transfer"))
from clinical import difference


def options(percent, tolerance):
    return {
        b - f
        for b in range(1, 41)
        for f in range(41)
        if abs(100 * (f - b) / b - percent) <= tolerance
    }


def counts(changes, cutoff):
    return [
        sum(all(v >= cutoff for v in values) for values in changes),
        sum(any(v >= cutoff for v in values) for values in changes),
    ]


def summarize(data, column, tolerance, cutoff):
    changes = [options(p, tolerance) for p in data[column]]
    if not all(changes):
        return {"feasible": False}
    arms = {
        arm: counts([v for v, a in zip(changes, data.arm) if a == arm], cutoff)
        for arm in ("quercetin", "placebo")
    }
    a, b = arms["quercetin"], arms["placebo"]
    scenarios = [
        difference(i, 9, j, 5)
        for i in range(a[0], a[1] + 1)
        for j in range(b[0], b[1] + 2)
    ]
    # Treat the current-smoker summary as a separate sensitivity: the paper
    # does not explicitly label its dispersion or units in this sentence.
    current = [
        v
        for v, r in zip(changes, data.itertuples())
        if r.arm == "quercetin" and r.smoking == "current"
    ]
    matching = [
        sum(v >= cutoff for v in pattern)
        for pattern in itertools.product(*current)
        if sum(pattern) == 25 and abs(stdev(pattern) - 3.775) < 0.0005
    ]
    former = counts(
        [
            v
            for v, r in zip(changes, data.itertuples())
            if r.arm == "quercetin" and r.smoking == "former"
        ],
        cutoff,
    )
    return {
        "feasible": True,
        "observed_counts": arms,
        "randomized_counts": {"quercetin": a, "placebo": [b[0], b[1] + 1]},
        "observed_difference_bounds": [a[0] / 9 - b[1] / 4, a[1] / 9 - b[0] / 4],
        "randomized_difference_bounds": [
            min(r[0] for r in scenarios),
            max(r[0] for r in scenarios),
        ],
        "randomized_newcombe95_envelope": [
            min(r[1] for r in scenarios),
            max(r[2] for r in scenarios),
        ],
        "quercetin_count_if_smoker_mean_and_sample_sd_are_absolute_points": [
            min(matching) + former[0],
            max(matching) + former[1],
        ]
        if matching
        else None,
    }


def main():
    data = pd.read_csv(ROOT / "figure.csv")
    result = []
    for panel in ("supplement", "main"):
        for tolerance in (0.5, 1.0, 2.0):
            for cutoff in (1, 2, 3, 4):
                result.append(
                    dict(
                        panel=panel,
                        tolerance_pct_points=tolerance,
                        cat_point_cutoff=cutoff,
                        **summarize(data, panel + "_pct", tolerance, cutoff),
                    )
                )
    (ROOT / "treatment.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()

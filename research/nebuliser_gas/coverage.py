"""Bound the number of people missed by different measurement schedules."""

import argparse
from itertools import product

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from source import load, record


def bounds(counts, overlaps=None, require_listed_positive=False):
    # Allocate at most 18 threshold-positive people across compatible time
    # histories. The other 27 never cross the threshold. Early termination of
    # the oxygen exposure did not end data collection in that participant.
    minutes = [5, 6, 10, 15, 25, 26, 30, 35]
    ever = counts["At any time point"]["oxygen"][0]
    patterns = np.array(list(product(range(2), repeat=len(minutes))))
    if require_listed_positive:
        patterns = patterns[patterns.any(axis=1)]
    status = dict(zip(minutes, patterns.T, strict=True))
    intercept = np.ones(len(patterns), dtype=int)
    rows = [intercept, *patterns.T]
    totals = [ever, *[counts[str(t)]["oxygen"][0] for t in minutes]]
    if counts["20"]["oxygen"] != [0, 45]:
        raise ValueError("Washout no longer all negative")
    if overlaps is not None:
        rows.extend([status[6] * status[15], status[26] * status[35]])
        totals.extend(overlaps)
    constraints = LinearConstraint(rows, totals, totals)

    def extremes(objective):
        extrema = []
        for sign in [1, -1]:
            fit = milp(
                sign * objective,
                integrality=intercept,
                bounds=Bounds(0, ever),
                constraints=constraints,
            )
            if not fit.success:
                raise ValueError(fit.message)
            witness = np.rint(fit.x).astype(int)
            if np.any(witness < 0) or not np.array_equal(
                np.array(rows) @ witness, totals
            ):
                raise ValueError("Integer certificate violates source constraints")
            extrema.append(int(objective @ witness))
        return extrema

    none_early = (1 - status[6]) * (1 - status[26])
    none_end = (1 - status[15]) * (1 - status[35])
    return {
        "ever_positive_missed_by_two_early_checks": extremes(none_early),
        "ever_positive_missed_by_two_end_checks": extremes(none_end),
        "negative_at_both_early_positive_at_an_end": extremes(
            none_early * (1 - none_end)
        ),
        "negative_at_6_positive_at_a_later_listed_time": extremes(
            (1 - status[6]) * patterns[:, 2:].any(axis=1)
        ),
    }


def coverage():
    counts = load("observations.json")["threshold_counts"]
    score = load("results.json")
    overlaps = [score[p]["inferred"]["both"] for p in ["first", "second"]]
    return {
        population: {
            evidence: bounds(counts, paired, exact)
            for evidence, paired in [
                ("counts_only", None),
                ("with_inferred_pairs", overlaps),
            ]
        }
        for population, exact in [
            ("allow_unlisted_rises", False),
            ("all_rises_listed", True),
        ]
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    record("coverage.json", coverage(), parser.parse_args().write)

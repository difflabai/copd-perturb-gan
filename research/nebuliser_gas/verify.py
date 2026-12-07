"""Independently verify paired inference, model scores, coverage and external contrasts."""

from hashlib import sha256

import numpy as np
from forecast import forecast
from scipy.stats import norm
from source import ROOT, load


def verify():
    results = load("results.json")
    methods = forecast()["late_risk"]
    for section, expected in [
        ("first", [[31, 8], [1, 5]]),
        ("second", [[29, 6], [2, 8]]),
    ]:
        arr = np.array(expected)
        # Expand frequencies only to cross-check arithmetic. These are tables
        # inferred for a single period and carry no identities across periods.
        early, late = np.repeat([[0, 0], [0, 1], [1, 0], [1, 1]], arr.ravel(), axis=0).T
        delta = late - early
        lo, hi = (
            np.array(
                norm.interval(
                    0.95, loc=delta.mean(), scale=delta.std() / np.sqrt(len(delta))
                )
            )
            * 100
        )
        np.testing.assert_allclose(
            [lo, hi], results[section]["inferred"]["paired_ci_percent"]
        )
        for m, p in methods.items():
            score = np.mean((np.array(p)[early] - late) ** 2)
            np.testing.assert_allclose(score, results[section]["metrics"]["brier"][m])
    coverage = load("coverage.json")
    for source in coverage.values():
        for bounds in source.values():
            # Union of the two positive sets among the 18 ever-positive people.
            for (a, b), key in [
                ((6, 10), "ever_positive_missed_by_two_early_checks"),
                ((13, 14), "ever_positive_missed_by_two_end_checks"),
            ]:
                assert bounds[key] == [max(0, 18 - a - b), 18 - max(a, b)]
    effects = results["cross_study"]["timepoints"]
    # Read independently from the rounded oxygen-minus-air means in Table II.
    np.testing.assert_allclose(
        [r["arterial_no_retention"] for r in effects],
        np.array([0.15, 0.24, 0.34, 0.32]) * 7.5,
    )
    np.testing.assert_allclose(
        [r["arterial_retention"] for r in effects],
        np.array([0.63, 1, 1.15, 0.49]) * 7.5,
    )
    assert results["capillary_35min"]["minimum_missed_by_transcutaneous"] == 3
    spec = ROOT.parent / "replication_priorities" / "inputs" / "formulation.json"
    assert (
        sha256(spec.read_bytes()).hexdigest()
        == "d05242cc708831f50e7d6fca2f3166ab557727e630f03ba25b063b502716a12a"
    )
    print(
        "Verified paired limits, scores, union bounds, arterial contrasts, assay counts and formulation."
    )


if __name__ == "__main__":
    verify()

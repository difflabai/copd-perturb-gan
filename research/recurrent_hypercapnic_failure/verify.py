"""Check plotted outcomes, published margins, hypothetical subgroup tables and forecast arithmetic."""

import json
from itertools import product

import numpy as np
from order_stats import METHODS, count_options

from data import ROOT


def check_quartiles(n, summary):
    # Independent sorted integer samples with one repeated high value. These
    # supply witnesses for the extremes used to interpret the AHRF quartiles.
    samples = np.asarray(
        [
            [0] * z + [1] * o + [v] * (n - z - o)
            for z in range(n + 1)
            for o in range(n - z + 1)
            for v in range(2, 7)
        ]
    )
    observed_counts = np.column_stack(((samples >= 1).sum(1), (samples >= 2).sum(1)))
    for method, tol in product(METHODS, (0, 0.5)):
        q = np.quantile(samples, [0.25, 0.5, 0.75], axis=1, method=method).T
        admissible = observed_counts[np.max(np.abs(q - summary), axis=1) <= tol]
        computed = np.array(count_options(n, summary, method, tol))
        assert np.array_equal(admissible.min(0), computed.min(0))
        assert np.array_equal(admissible.max(0), computed.max(0))


def main():
    results = json.loads((ROOT / "results.json").read_text())
    source = json.loads((ROOT / "denmark.json").read_text())
    figures = json.loads((ROOT / "figures.json").read_text())
    n = source["randomized"]
    c = np.asarray(results["ahrf_or_death"]["counts"])
    assert list(c) == [12, 17]
    assert results["death_counts_at_90_from_curves"] == [1, 2]
    for name, info in figures.items():
        for i, arm in enumerate(info["arms"]):
            # Independently integrate the survival rectangles.
            times = np.r_[0, arm["event_days_approx"], 365.0]
            area = np.diff(times) @ ((n[i] - np.arange(len(times) - 1)) / n[i])
            assert np.isclose(area, results["time"][name]["arm_mean_days"][i])
    for i, total in enumerate(n):
        check_quartiles(total, source["table_1_prior_ahrf_quartiles"][i])
        check_quartiles(total, source["table_3_ahrf_admission_quartiles"][i])
    for m, expected in [("mortality_table", [9, 5]), ("mortality_figure", [8, 6])]:
        outcome = results[m]
        deaths = outcome["mortality"]["counts"]
        assert deaths == expected
        binary = np.concatenate([np.arange(x) < k for k, x in zip(deaths, n)])
        for model, probabilities in results["probabilities"].items():
            assert np.isclose(
                np.mean((binary - np.repeat(probabilities, n)) ** 2),
                outcome["mortality_brier"][model],
            )
        for bounds in outcome["bounds"].values():
            assert (
                bounds["interaction_examples"][0]["interaction"]
                < 0
                < bounds["interaction_examples"][1]["interaction"]
            )
            for assignment in bounds["interaction_examples"]:
                contrasts = []
                for i, arm in enumerate(("niv", "control")):
                    high, low = (
                        np.asarray(assignment[arm][j])
                        for j in ("with_history", "without_history")
                    )
                    margins = high + low
                    assert (
                        min(*high, *low) >= 0
                        and sum(margins) == n[i]
                        and sum(margins[:3]) == c[i]
                    )
                    assert (
                        sum(high) == source["table_1_frequent_prior_ahrf"][i]
                        and sum(margins[:2]) == deaths[i]
                    )
                    contrasts.append(
                        (high[0] + high[2]) / sum(high) - (low[0] + low[2]) / sum(low)
                    )
                assert np.isclose(
                    contrasts[1] - contrasts[0], assignment["interaction"]
                )
        assert (
            outcome["mortality_brier"]["source_arm"]
            < outcome["mortality_brier"]["primary"]
        )
    print(
        "Verified survival areas, admission quartile extrema, subgroup allocations and binary scores."
    )


if __name__ == "__main__":
    main()

"""Evaluate acute oxygen response as a gate for a longer home assessment."""

import argparse

import pandas as pd
from scipy.stats import binomtest, hypergeom
from walk_data import save


def evaluate(write):
    # Eaton et al., Table 3 and the subsequent "Clinical preference" paragraph.
    # The preference of the seven with neither measured response is unavailable.
    groups = pd.DataFrame(
        [
            (True, True, 17, 12),
            (True, False, 11, 6),
            (False, True, 6, 2),
            (False, False, 7, None),
        ],
        columns=["acute_response", "later_crq_response", "people", "wanted_oxygen"],
    )
    groups["wanted_oxygen"] = groups.wanted_oxygen.astype("Int64")
    n = groups.people.sum()
    slots = groups.loc[groups.acute_response, "people"].sum()
    assert (n, slots, groups.wanted_oxygen.sum()) == (41, 28, 20)
    assert groups.loc[groups.later_crq_response, "wanted_oxygen"].notna().all()

    results = []
    for endpoint, counts in [
        ("later_crq_response", groups.people.where(groups.later_crq_response, 0)),
        (
            "later_crq_and_wanted_oxygen",
            groups.wanted_oxygen.where(groups.later_crq_response, 0),
        ),
    ]:
        total = counts.sum()
        found = counts[groups.acute_response].sum()
        # A lottery of exactly 28 slots is sampled without replacement.
        lottery = hypergeom(n, total, slots)
        lottery_low, lottery_high = lottery.interval(0.95)
        for name, numerator, denominator in [
            ("sensitivity", found, total),
            ("response_among_acute_responders", found, slots),
            ("response_among_acute_nonresponders", total - found, n - slots),
        ]:
            interval = binomtest(int(numerator), int(denominator)).proportion_ci(
                method="wilson"
            )
            results.append(
                {
                    "endpoint": endpoint,
                    "measure": name,
                    "numerator": numerator,
                    "denominator": denominator,
                    "proportion": numerator / denominator,
                    "wilson_lower": interval.low,
                    "wilson_upper": interval.high,
                    "people": n,
                    "slots": slots,
                    "found": found,
                    "missed": total - found,
                    "selected_without_endpoint": slots - found,
                    "uniform_expected": lottery.mean(),
                    "uniform_lower_count": lottery_low,
                    "uniform_upper_count": lottery_high,
                }
            )
    save(groups, "home_trial_counts.csv", write)
    save(pd.DataFrame(results), "home_trial_results.csv", write)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    evaluate(parser.parse_args().write)

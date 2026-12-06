"""Evaluate randomized arm counts, sampling uncertainty and missing outcome bounds."""

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1]))
from research.absolute_benefit.score import risk_difference


def run():
    rows = []
    for r in pd.read_csv(ROOT / "counts.csv").itertuples():
        if not (
            0 <= r.home_events <= r.home_observed <= r.home_randomized
            and 0 <= r.other_events <= r.other_observed <= r.other_randomized
        ):
            raise ValueError("Invalid event or observation counts")
        lo, estimate, hi = risk_difference(
            r.home_events, r.home_observed, r.other_events, r.other_observed
        )
        # Enumerate worst feasible outcomes among the randomized people outside the observed denominator.
        low = (
            r.home_events / r.home_randomized
            - (r.other_events + r.other_randomized - r.other_observed)
            / r.other_randomized
        )
        high = (
            r.home_events + r.home_randomized - r.home_observed
        ) / r.home_randomized - r.other_events / r.other_randomized
        rows.append(
            {
                "trial": r.trial,
                "endpoint": r.endpoint,
                "observed_difference_pp": 100 * estimate,
                "lo95_pp": 100 * lo,
                "hi95_pp": 100 * hi,
                "sample_lower_pp": 100 * low,
                "sample_upper_pp": 100 * high,
            }
        )
    pd.DataFrame(rows).to_csv(
        ROOT / "count_results.csv", index=False, float_format="%.12g"
    )


if __name__ == "__main__":
    run()

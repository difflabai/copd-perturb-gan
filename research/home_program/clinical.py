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
            0 <= r.program_events <= r.program_observed <= r.program_randomized
            and 0
            <= r.comparator_events
            <= r.comparator_observed
            <= r.comparator_randomized
        ):
            raise ValueError("Invalid event or observation counts")
        lo, estimate, hi = risk_difference(
            r.program_events,
            r.program_observed,
            r.comparator_events,
            r.comparator_observed,
        )
        # Enumerate worst feasible outcomes among the randomized people outside the observed denominator.
        low = (
            r.program_events / r.program_randomized
            - (r.comparator_events + r.comparator_randomized - r.comparator_observed)
            / r.comparator_randomized
        )
        high = (
            r.program_events + r.program_randomized - r.program_observed
        ) / r.program_randomized - r.comparator_events / r.comparator_randomized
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

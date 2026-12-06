"""Extreme assignments for the missing participants' binary fall status."""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent


def main():
    rows = pd.read_csv(ROOT / "faller_counts.csv").set_index("arm")
    if (
        set(rows.index) != {"active", "control"}
        or not (
            (rows.fallers <= rows.observed) & (rows.observed <= rows.randomized)
        ).all()
    ):
        raise ValueError("invalid randomized, observed or faller counts")
    missing = rows.randomized - rows.observed
    low = rows.fallers / rows.randomized
    high = (rows.fallers + missing) / rows.randomized
    observed = rows.fallers / rows.observed
    pd.DataFrame(
        [
            {
                "risk_difference_observed": observed.active - observed.control,
                "risk_difference_low": low.active - high.control,
                "risk_difference_high": high.active - low.control,
                "active_without_status": missing.active,
                "control_without_status": missing.control,
            }
        ]
    ).to_csv(ROOT / "faller_sensitivity.csv", index=False, float_format="%.12g")


if __name__ == "__main__":
    main()

"""Reconstruct crude rates outside the low-vitamin-D subgroup from PRECOVID Table 2."""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent


def remaining_rate(total_n, total_rate, subgroup_n, subgroup_rate):
    # Rounded crude rates imply a range of compatible person-time denominators.
    e = total_n - subgroup_n

    def time(rate_delta, subgroup_delta):
        return total_n / (total_rate + rate_delta) - subgroup_n / (
            subgroup_rate + subgroup_delta
        )

    return e, e / time(0, 0), e / time(-0.005, 0.005), e / time(0.005, -0.005)


def main():
    table = pd.read_csv(ROOT / "observed_rates.csv").set_index("study")
    overall, low = table.loc["PRECOVID"], table.loc["PRECOVID low baseline subgroup"]
    a, b = [
        remaining_rate(
            overall[f"{arm}_events"],
            overall[f"{arm}_per_py"],
            low[f"{arm}_events"],
            low[f"{arm}_per_py"],
        )
        for arm in ("active", "control")
    ]
    result = {
        "other_active_events": a[0],
        "other_control_events": b[0],
        "other_active_per_py": a[1],
        "other_control_per_py": b[1],
        "other_crude_irr": a[1] / b[1],
        "other_rounding_min": a[2] / b[3],
        "other_rounding_max": a[3] / b[2],
        "low_crude_irr": low.active_per_py / low.control_per_py,
    }
    pd.DataFrame([result]).to_csv(
        ROOT / "clinical_contrast.csv", index=False, float_format="%.10f"
    )


if __name__ == "__main__":
    main()

"""Translate recurrent exacerbation rate comparisons into treatment burden."""

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent


def table(data):
    rows = []
    for endpoint in data["outcomes"]:
        baseline = endpoint["control_rate"]
        low, mid, high = [
            baseline * (1 - endpoint[key])
            for key in ("ratio_high", "ratio", "ratio_low")
        ]
        for minimum in data["minimum_prevented_per_year"]:
            rows.append(
                {
                    "endpoint": endpoint["name"],
                    "reference_rate": baseline,
                    "active_rate": endpoint["active_rate"],
                    "raw_difference_per_100py": 100
                    * (baseline - endpoint["active_rate"]),
                    "adjusted_prevented_per_100py": 100 * mid,
                    "conditional_lower95": 100 * low,
                    "conditional_upper95": 100 * high,
                    "minimum_prevented_per_year": minimum,
                    "net_above_min_per_100py": 100 * (mid - minimum),
                    "point_administrations_per_episode_prevented": data[
                        "administrations_per_year"
                    ]
                    / mid
                    if mid > 0
                    else None,
                    "status": "lower limit above"
                    if low > minimum
                    else "upper limit below"
                    if high < minimum
                    else "unresolved",
                }
            )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    table(json.loads((ROOT / "clinical_inputs.json").read_text())).to_csv(
        ROOT / "burden.csv", index=False, float_format="%.12g"
    )

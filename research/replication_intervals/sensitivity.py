"""Bound the three-year crude absolute difference using all randomized participants."""

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent


def main():
    target = json.loads((ROOT / "confirmation.json").read_text())
    main_endpoint = next(
        row for row in target["contrasts"] if row["endpoint"] == target["primary"]
    )
    active, n, control, observed_control = main_endpoint["events"]
    total = target["allocation"]
    if n != total["oxygen"] or observed_control > total["sham"]:
        raise ValueError("Unexpected three-year ascertainment pattern")
    rows = []
    for missing_events in range(total["sham"] - observed_control + 1):
        benefit = 100 * ((control + missing_events) / total["sham"] - active / n)
        rows.append(
            dict(
                missing_sham_events=missing_events,
                randomized_oxygen=n,
                randomized_sham=total["sham"],
                control_minus_oxygen=benefit,
            )
        )
    pd.DataFrame(rows).to_csv(
        ROOT / "sensitivity.csv", index=False, float_format="%.8f"
    )


if __name__ == "__main__":
    main()

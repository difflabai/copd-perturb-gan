"""Standardize the two 52-week responder contrasts and report separate safety counts."""

import json

import numpy as np
import pandas as pd
from outcomes import ROOT, difference


def main():
    saf = pd.read_csv(ROOT / "safety.csv").set_index(["cohort", "arm"])
    counts = []
    effects = []
    harms = []
    for cohort in (0, 1):
        frame = pd.read_csv(ROOT / f"cohort{cohort}.csv").set_index("arm")
        a, c = frame.loc["active"], frame.loc["comparator"]
        counts.append(int(a.analyzed + c.analyzed))
        effects.append(difference(a.events, a.analyzed, c.events, c.analyzed))
        active, control = saf.loc[(cohort, "active")], saf.loc[(cohort, "comparator")]
        harms.append(
            {
                endpoint: difference(
                    active[endpoint],
                    active.safety_population,
                    control[endpoint],
                    control.safety_population,
                )
                for endpoint in ["any_serious_event", "deaths"]
            }
        )
    # Standardize to the actual analyzed trial mix. Independent trials permit
    # variance recovery from the separate score limits in each direction.
    weights = np.array(counts) / sum(counts)
    points, lower, upper = np.array(effects).T
    pooled = weights @ points
    result = {
        "analysis_population_weights": weights.tolist(),
        "standardized_difference_and_95ci": [
            pooled,
            pooled - np.linalg.norm(weights * (points - lower)),
            pooled + np.linalg.norm(weights * (upper - points)),
        ],
        "safety_difference_and_95ci_by_cohort": harms,
    }
    target = pd.read_csv(ROOT / "cohort1.csv").set_index("arm")
    thresholds = pd.read_csv(ROOT / "notus_thresholds.csv").set_index(
        "minimum_sgrq_drop"
    )
    arms = ["active", "comparator"]
    if (
        not thresholds.loc[4, arms].equals(target.loc[arms, "events"])
        or (thresholds.diff().dropna() > 0).any().any()
    ):
        raise ValueError("Nested NOTUS responder counts disagree")
    result["notus_sgrq_absolute_difference_and_95ci"] = {
        int(cut): difference(
            row.active,
            target.loc["active", "analyzed"],
            row.comparator,
            target.loc["comparator", "analyzed"],
        )
        for cut, row in thresholds.iterrows()
    }
    (ROOT / "details.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()

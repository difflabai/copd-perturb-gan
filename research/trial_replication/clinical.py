"""Translate the frozen forecasts to the units used for a treatment decision."""

from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
METHODS = ["anchor", "no_effect", "gaussian", "empirical", "primary", "challenger"]


def clinical():
    trials = pd.read_csv(ROOT / "scored_trials.csv")
    out = trials[["drug", "trial"]].copy()
    out["follow_up_weeks"] = trials.weeks
    out["active_events_per_patient_year"] = trials.active_rate
    out["placebo_events_per_patient_year"] = trials.placebo_rate
    out["observed_events_averted_per_100_patient_years"] = 100 * (
        trials.placebo_rate - trials.active_rate
    )
    out["observed_adjusted_rate_ratio"] = trials.rate_ratio
    out["observed_ratio_lower95"] = trials.lower95
    out["observed_ratio_upper95"] = trials.upper95
    for method in METHODS:
        out[method + "_averted_per_100_patient_years_at_observed_control_rate"] = (
            100 * trials.placebo_rate * (-np.expm1(-trials[method]))
        )
    out["source"] = trials.source
    out.to_csv(ROOT / "clinical_effects.csv", index=False, float_format="%.9g")


if __name__ == "__main__":
    clinical()

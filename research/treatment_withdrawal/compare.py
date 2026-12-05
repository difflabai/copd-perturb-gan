"""Compare locked initiation forecasts against randomized withdrawal cohorts."""

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
MODEL_DIR = HERE.parent / "patient_outcomes"
METHODS = ["null", "pooled", "shrinkage", "primary", "challenger"]


def freeze():
    design = json.loads((HERE / "design.json").read_text())
    forecasts = pd.read_csv(MODEL_DIR / "forecasts.csv").set_index("condition")
    selected = forecasts.loc[design["condition"], METHODS]
    frozen = {
        "condition": design["condition"],
        "development_sha256": hashlib.sha256(
            (MODEL_DIR / "development.csv").read_bytes()
        ).hexdigest(),
        "forecast": selected.to_dict(),
        "trials": design["withdrawal_trials"],
    }
    (HERE / "locked.json").write_text(json.dumps(frozen, indent=2) + "\n")


def score():
    locked = json.loads((HERE / "locked.json").read_text())
    design = json.loads((HERE / "design.json").read_text())
    current = hashlib.sha256((MODEL_DIR / "development.csv").read_bytes()).hexdigest()
    if (
        locked["development_sha256"] != current
        or locked["trials"] != design["withdrawal_trials"]
        or locked["condition"] != design["condition"]
        or set(locked["forecast"]) != set(METHODS)
    ):
        raise ValueError("frozen predictions and study design disagree")
    observed = pd.read_csv(HERE / "withdrawal.csv")
    if observed.trial.tolist() != locked["trials"] or observed.trial.duplicated().any():
        raise ValueError("withdrawal panel differs from design")
    records = []
    for row in observed.itertuples(index=False):
        if pd.isna(row.continued_value) and pd.isna(row.withdrawn_value):
            continued = row.continued_events / row.continued_n
            withdrawn = row.withdrawn_events / row.withdrawn_n
        else:
            continued, withdrawn = row.continued_value / 100, row.withdrawn_value / 100
        if not 0 < continued < 1 or not 0 < withdrawn < 1:
            raise ValueError("undefined or invalid event risk")
        effect = np.log(continued / withdrawn)
        for method, forecast in locked["forecast"].items():
            record = {
                "trial": row.trial,
                "method": method,
                "effect": effect,
                "forecast": forecast,
                "absolute_error": abs(forecast - effect),
            }
            record["observed_averted_per_1000"] = 1000 * (withdrawn - continued)
            record["forecast_averted_per_1000_at_observed_withdrawal_risk"] = (
                1000 * withdrawn * (1 - np.exp(forecast))
            )
            records.append(record)
    scores = pd.DataFrame(records)
    scores.to_csv(HERE / "scored.csv", index=False, float_format="%.9g")
    scores.groupby("method").absolute_error.mean().reindex(METHODS).to_csv(
        HERE / "mean_errors.csv", float_format="%.9g"
    )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["freeze", "score"])
    if parser.parse_args().stage == "freeze":
        freeze()
    else:
        score()

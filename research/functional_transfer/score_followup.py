"""Score frozen S4 forecasts against the paired alveolar panel."""

import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def score_followup():
    truth = pd.read_csv(ROOT / "followup_outcomes.csv")
    pred = pd.read_csv(ROOT / "followup_forecasts.csv")
    # S4C spans 0 to 1.5 normalized counts between ordinates 194 and 44.
    points_per_pixel = 150 / (194 - 44)
    truth["target"] = (truth.smoke_y - truth.treated_y) * points_per_pixel
    truth["eligible"] = truth.smoke_y > truth.healthy_y
    paired = pred.merge(
        truth[["compound", "target", "eligible"]], on="compound", validate="one_to_one"
    )
    if len(paired) != 4:
        raise ValueError("incomplete follow-up")
    paired.to_csv(ROOT / "followup_scored.csv", index=False, float_format="%.10g")


if __name__ == "__main__":
    score_followup()

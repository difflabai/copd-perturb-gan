"""Link the respiratory quality-of-life response to five week-eight adverse-event items."""

import json
import sys
from pathlib import Path

import pandas as pd
from clinical_result import component_counts, estimates, threshold

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "functional_response"))
from records import trial_file


def run():
    items = [
        "adverse_irritation_2",
        "adverse_allergic_2",
        "adverse_taste_2",
        "adverse_teeth_2",
        "adverse_other_wk8_adj",
    ]
    rows = pd.read_csv(
        trial_file(),
        usecols=["subject_id", "randassign", "sgrq_total_changew8", *items],
    ).set_index("subject_id")
    if not rows[items].stack().isin([0, 1]).all():
        raise ValueError("Invalid week-eight adverse-event code")
    any_event = rows[items].eq(1).any(axis=1)
    second = (
        (~any_event)
        .astype("boolean")
        .where(any_event | rows[items].notna().all(axis=1))
    )
    frame = pd.DataFrame(
        {
            "arm": rows.randassign,
            "benefit": threshold(-rows.sgrq_total_changew8, 4),
            "second": second,
        }
    )
    frame["response"] = frame.benefit & frame.second
    result = estimates(frame, ["active"], "placebo")
    result["components"] = component_counts(frame)
    result["week8_items"] = {
        arm: {
            i: {"reported": int(g[i].sum()), "assessed": int(g[i].count())}
            for i in items
        }
        for arm, g in rows.groupby("randassign")
    }
    (ROOT / "clinical.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run()

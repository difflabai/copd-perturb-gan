"""Separate trial follow-up and assigned-treatment persistence in INTREPID."""

import numpy as np
import pandas as pd
from analyze import ARMS, ROOT, contrast, save


def main():
    drug = pd.read_csv(ROOT / "treatment_flow.csv").set_index("arm").loc[list(ARMS)]
    trial = (
        pd.read_csv(ROOT / "target.csv")
        .query('study=="pragmatic"')
        .set_index("arm")
        .loc[list(ARMS)]
    )
    n = drug.randomized.to_numpy()
    if not np.array_equal(n, trial.total) or not np.array_equal(
        drug.iloc[:, 1:].sum(axis=1), n
    ):
        raise ValueError("Disposition categories must account for the randomized arms")
    # The trial defined treatment completion as attendance at the last visit while
    # still receiving all randomized components.
    followup_only = trial.completed - drug.treatment_completed
    if (followup_only < 0).any():
        raise ValueError("Impossible follow-up count")
    outcomes = {
        "trial noncompletion": n - trial.completed,
        "assigned treatment noncompletion": n - drug.treatment_completed,
        "completed visit without completing assigned treatment": followup_only,
        **{name: drug[name] for name in drug.columns[2:]},
    }
    result = []
    for outcome, values in outcomes.items():
        y = values.to_numpy()
        diff, low, high = contrast(y, n)
        result.append(
            {
                "outcome": outcome,
                "simpler_count": y[0],
                "simpler_total": n[0],
                "reference_count": y[1],
                "reference_total": n[1],
                "difference": diff,
                "lower95": low,
                "upper95": high,
            }
        )
    save("disposition_effects", result)


if __name__ == "__main__":
    main()

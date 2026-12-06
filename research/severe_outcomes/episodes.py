"""Bound the number of patients with a severe exacerbation from episode totals."""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent


def bounds(people, affected, moderate, severe):
    if (
        min(people, affected, moderate, severe) < 0
        or not 0 <= affected <= min(people, moderate + severe)
        or bool(affected) != bool(moderate + severe)
    ):
        raise ValueError("Inconsistent participant and episode counts")
    # At most one distinct patient per severe episode. Moderate episodes alone
    # can cover at most one additional patient each; recurrences are unrestricted.
    return max(int(severe > 0), affected - moderate), min(affected, severe)


def main():
    arms = pd.read_csv(ROOT / "enhance.csv").set_index(
        ["trial", "arm"], verify_integrity=True
    )
    ranges = [bounds(*row) for row in arms.itertuples(index=False, name=None)]
    arms["min_people_severe"], arms["max_people_severe"] = zip(*ranges)
    arms.to_csv(ROOT / "people_bounds.csv")
    rows = []
    for trial, group in arms.groupby(level="trial"):
        active, control = (
            group.droplevel("trial").loc[["active", "control"]].itertuples()
        )
        rows.append(
            {
                "trial": trial,
                "risk_difference_min": active.min_people_severe / active.participants
                - control.max_people_severe / control.participants,
                "risk_difference_max": active.max_people_severe / active.participants
                - control.min_people_severe / control.participants,
            }
        )
    pd.DataFrame(rows).to_csv(
        ROOT / "difference_bounds.csv", index=False, float_format="%.15g"
    )


if __name__ == "__main__":
    main()

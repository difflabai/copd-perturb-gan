"""Classify published treatment contrasts against the trials' functional margins."""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent


def run():
    rows = pd.read_csv(ROOT / "functional_intervals.csv")
    if not (
        (rows.lower < rows.estimate)
        & (rows.estimate < rows.upper)
        & (rows.divisor > 0)
        & (rows.margin > 0)
    ).all():
        raise ValueError("Invalid functional interval")
    for column in ["lower", "estimate", "upper"]:
        rows[column] = rows[column] / rows.divisor
    rows["excludes_home_disadvantage"] = rows.lower > -rows.margin
    rows["within_both_margins"] = rows.excludes_home_disadvantage & (
        rows.upper < rows.margin
    )
    rows.drop(columns=["source", "divisor"]).to_csv(
        ROOT / "margins.csv", index=False, float_format="%.10g"
    )


if __name__ == "__main__":
    run()

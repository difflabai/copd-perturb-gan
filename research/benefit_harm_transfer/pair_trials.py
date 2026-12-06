"""Construct historical replication pairs independently of the target program."""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent


def adjacent(rows):
    pairs = []
    for drug, group in rows.sort_values(["year", "trial"]).groupby("drug"):
        studies = list(group.itertuples())
        for a, b in zip(studies, studies[1:]):
            pairs.append((drug, a.trial, b.trial, a.effect, a.se, b.effect))
    return pairs


def history():
    folder = ROOT.parent / "patient_outcomes"
    rows = pd.concat(
        [pd.read_csv(folder / file) for file in ["development.csv", "reserved.csv"]],
        ignore_index=True,
    )
    # The source preparation already excludes overlapping cohorts. Pick one arm
    # per trial alphabetically so a common placebo never enters two sequences.
    rows = rows.sort_values(["study", "arm"], kind="stable").drop_duplicates("study")
    rows = rows.rename(columns={"arm": "drug", "study": "trial"})
    rows["effect"] = -rows.effect
    return adjacent(rows)


def main():
    df = pd.DataFrame(
        history(),
        columns=["drug", "first", "next", "first_effect", "first_se", "next_effect"],
    )
    if (
        (df["first"] == df["next"]).any()
        or df.first_se.le(0).any()
        or df.duplicated(["drug", "first", "next"]).any()
    ):
        raise ValueError("Invalid trial pair or standard error")
    df["x"] = df.first_effect / df.first_se
    df["y"] = df.next_effect / df.first_se
    if not np.isfinite(df[["x", "y"]]).all().all():
        raise ValueError("Nonfinite trial contrast")
    df.to_csv(
        ROOT / "history.csv", index=False, float_format="%.12g", lineterminator="\n"
    )


if __name__ == "__main__":
    main()

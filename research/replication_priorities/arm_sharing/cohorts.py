"""Use NOTUS responder counts in the same spirometry subgroup as BOREAS."""

from pathlib import Path

from calibrate import read

HERE = Path(__file__).resolve().parent


def shared_rows(outcome):
    return read(HERE.parent / f"daily_function/draws_{outcome}.csv")


def targets(outcome):
    (row,) = [
        r
        for r in read(HERE.parent / "daily_function/observed.csv")
        if r["outcome"] == outcome and r["role"] == "evaluation"
    ]
    yield (
        "NOTUS FEV1 at least 50%",
        [int(row[a + "_events"]) / int(row[a + "_n"]) for a in ("active", "placebo")],
    )

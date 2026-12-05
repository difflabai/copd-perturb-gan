"""CLIMB, eight-week St George’s Respiratory Questionnaire response."""

import pandas as pd

URL = "https://zenodo.org/records/5706475/files/CLIMB_AnalysisDataset_BMJOpen_v4.csv?download=1"
SHA256 = "5b102663ba0ce5fe92a8a2bcf5b757a6353b1b92071261ec6d72d7673723e60e"
FILENAME = "CLIMB_AnalysisDataset_BMJOpen_v4.csv"
CONTROL = "placebo"


def load(path):
    cols = [
        "subject_id",
        "randassign",
        "withdrawn",
        "sgrq_total_score_visit1",
        "sgrq_total_changew8",
        "pack_years",
        "current_smoker",
    ]
    data = pd.read_csv(path, usecols=cols).set_index("subject_id")
    if set(data.randassign) != {CONTROL, "active"}:
        raise ValueError("Unexpected treatment labels")
    return data.assign(
        arm=data.randassign,
        baseline=data.sgrq_total_score_visit1,
        margin=-data.sgrq_total_changew8 - 4,
    )

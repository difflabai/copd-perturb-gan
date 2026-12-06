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
        "bcss_changew8",
        "adverse_irritation_2",
        "adverse_teeth_2",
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


def additional_outcomes(data):
    result = {}
    for arm, frame in data.groupby("arm"):
        result[arm] = {
            "bcss_measured": int(frame.bcss_changew8.count()),
            "mean_bcss_change": float(frame.bcss_changew8.mean()),
            "oral_irritation_n": int(frame.adverse_irritation_2.count()),
            "oral_irritation_events": int(frame.adverse_irritation_2.sum()),
            "teeth_discoloration_n": int(frame.adverse_teeth_2.count()),
            "teeth_discoloration_events": int(frame.adverse_teeth_2.sum()),
            "withdrawn": int(frame.withdrawn.sum()),
            "current_smokers": int(frame.current_smoker.sum()),
            "median_pack_years": float(frame.pack_years.median()),
            "mean_sgrq_change": float(frame.sgrq_total_changew8.mean()),
            "sd_sgrq_change": float(frame.sgrq_total_changew8.std()),
        }
    return result

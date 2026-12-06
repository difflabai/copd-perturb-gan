"""Author-released before/after records from the six-week COPD rehabilitation study."""

import pandas as pd
import pyreadstat

URL = "https://data.mendeley.com/public-files/datasets/xxfn9py9s8/files/1ec1eac8-7e95-46e5-bff8-3e254bdcaf7c/file_downloaded"
MIRROR_URL = "https://elsevier.digitalcommonsdata.com/public-files/datasets/xxfn9py9s8/files/1ec1eac8-7e95-46e5-bff8-3e254bdcaf7c/file_downloaded"
SHA256 = "1258dfd3b71c761e674186a20c67c2c55f8ff1269fe4a2dd229adfbf9bc5ef49"
FILENAME = "lung.sav"
FEATURES = ["baseline_adl", "baseline_balance"]


def read_participants(path):
    cols = [
        "PATIENT_ID",
        "GROUP",
        "PRE_ADL",
        "PRE_BAL",
        "POST_ADL",
        "PRE_FEV1",
        "POST_FEV1",
        "PRE_FVC",
        "POST_FVC",
        "PRE_FEV1_FVC",
        "POST_FEV1_FVC",
        "PRE_COG",
        "POST_COG",
        "POST_BAL",
    ]
    df, _ = pyreadstat.read_sav(path, usecols=cols)
    if set(df.GROUP) != {1, 2}:
        raise ValueError("unexpected assignment codes")
    df = df.set_index("PATIENT_ID")
    return df.assign(arm=df.GROUP.eq(2).astype(int)).rename(
        columns={
            "PRE_ADL": "baseline_adl",
            "PRE_BAL": "baseline_balance",
            "POST_ADL": "outcome",
        }
    )


def training_outcome(frame):
    return frame.outcome.to_numpy()

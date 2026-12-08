"""Read the public SPSS file, keeping the reserved follow-ups closed during fitting."""

import hashlib
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import numpy as np
import pandas as pd
import pyreadstat

HERE = Path(__file__).resolve().parent
URL = "https://data.mendeley.com/public-api/zip/xxfn9py9s8/download/1"
SHA = "1258dfd3b71c761e674186a20c67c2c55f8ff1269fe4a2dd229adfbf9bc5ef49"
FEATURES = ["PRE_ADL", "PRE_BAL"]
POST = ["POST_ADL", "POST_BAL", "POST_COG", "POST_FEV1", "POST_FVC", "POST_FEV1_FVC"]
BASE = [
    "PATIENT_ID",
    "GROUP",
    "AGE",
    "GENDER",
    "HEIGHT",
    "WEIGHT",
    "BMI",
    *FEATURES,
    "PRE_COG",
    "PRE_FEV1",
    "PRE_FVC",
    "PRE_FEV1_FVC",
]


def source(cache):
    cache.mkdir(parents=True, exist_ok=True)
    path = cache / "trial.sav"
    if not path.exists():
        with (
            urlopen(URL, timeout=45) as response,
            ZipFile(BytesIO(response.read())) as archive,
        ):
            payload = archive.read("COPD Pulmonary Rehabilitation/study data.sav")
        if hashlib.sha256(payload).hexdigest() != SHA:
            raise ValueError("Downloaded trial differs from the repository checksum")
        path.write_bytes(payload)
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Cached trial differs from the repository checksum")
    return path


def baseline(cache):
    d, meta = pyreadstat.read_sav(source(cache), usecols=BASE)
    assert meta.column_names_to_labels["GROUP"] == "1 = control, 2 = experimental"
    assert d.PATIENT_ID.nunique() == len(d) == 60 and not d[BASE].isna().any().any()
    assert d.GROUP.value_counts().to_dict() == {1: 30, 2: 30}
    d["row"] = np.arange(len(d))
    d = d.set_index("PATIENT_ID").sort_index()
    d["held"] = True
    rng = np.random.default_rng(3441)
    for arm in [1, 2]:
        ids = d.index[d.GROUP == arm]
        d.loc[rng.permutation(ids)[:15], "held"] = False
    return d


def measured(cache, rows, columns):
    path = source(cache)
    frames = []
    for pid, rec in rows.iterrows():
        data, _ = pyreadstat.read_sav(
            path,
            row_offset=int(rec["row"]),
            row_limit=1,
            usecols=["PATIENT_ID", *columns],
        )
        assert data.PATIENT_ID.tolist() == [pid]
        frames.append(data.set_index("PATIENT_ID"))
    return rows.join(pd.concat(frames), validate="one_to_one")


def development(cache, d, arm):
    rows = d.loc[(~d.held) & (d.GROUP == arm)]
    frame = measured(cache, rows, ["POST_ADL"])
    raw = np.column_stack((frame[FEATURES], frame.PRE_ADL - frame.POST_ADL))
    assert raw.shape == (15, 3) and np.isfinite(raw).all()
    h = hashlib.sha256(
        "\n".join(frame.index).encode() + raw.astype("<f8").tobytes()
    ).hexdigest()
    return raw, h


def table(filename, frame, write):
    output = frame.to_csv(index=False, float_format="%.12g", lineterminator="\n")
    path = HERE / filename
    if write:
        path.write_text(output)
    elif path.read_text() != output:
        raise AssertionError(filename)

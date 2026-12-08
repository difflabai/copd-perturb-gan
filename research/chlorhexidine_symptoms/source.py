"""Read the published CLIMB file. The forecast path only reads development outcomes."""

import hashlib
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import pandas as pd

HERE = Path(__file__).resolve().parent
URL = "https://datadryad.org/api/v2/versions/150134/download"
FILE = "CLIMB_AnalysisDataset_BMJOpen_v4.csv"
SHA = "5b102663ba0ce5fe92a8a2bcf5b757a6353b1b92071261ec6d72d7673723e60e"
BASE = "sgrq_total_score_visit1"
END = "sgrq_total_score_visit2"
ARMS = ("active", "placebo")


def source(cache):
    path = cache / FILE
    if not path.exists():
        cache.mkdir(parents=True, exist_ok=True)
        with (
            urlopen(URL, timeout=60) as response,
            ZipFile(BytesIO(response.read())) as archive,
        ):
            payload = archive.read(FILE)
        assert hashlib.sha256(payload).hexdigest() == SHA
        path.write_bytes(payload)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA
    return path


def split(path):
    frame = pd.read_csv(path, usecols=["subject_id", "randassign", BASE]).rename(
        columns={"subject_id": "id", "randassign": "arm", BASE: "baseline"}
    )
    assert frame.id.is_unique and frame.baseline.between(0, 100).all()
    for arm, group in frame.groupby("arm"):
        order = sorted(
            group.index,
            key=lambda i: hashlib.sha256(
                ("climb-v1|" + frame.at[i, "id"]).encode()
            ).digest(),
        )
        frame.loc[order[::2], "split"] = "development"
        frame.loc[order[1::2], "split"] = "held"
    assert frame.groupby(["arm", "split"]).size().to_dict() == {
        (arm, part): count
        for arm, count in zip(ARMS, (12, 10))
        for part in ("development", "held")
    }
    return frame


def development(path, frame):
    dev = frame.loc[frame.split.eq("development")].copy()
    endpoint = pd.read_csv(
        path, usecols=[END], skiprows=lambda i: i > 0 and i - 1 not in dev.index
    )
    dev["improvement"] = dev.baseline - endpoint[END].to_numpy()
    return dev


def inputs(group):
    values = group[["baseline", "improvement"]].dropna().to_numpy(dtype=float)
    return values, hashlib.sha256(values.astype("<f8").tobytes()).hexdigest()


def save(frame, name, write):
    text = frame.to_csv(index=False, float_format="%.10g", lineterminator="\n")
    path = HERE / name
    if write:
        path.write_text(text)
    else:
        assert path.read_text() == text, name

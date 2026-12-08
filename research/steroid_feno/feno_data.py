"""Read the authors' deidentified workbook and keep participant units intact."""

import hashlib
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
FILE = "FeNO_data_revised.xlsx"
URL = f"https://zenodo.org/api/records/5012782/files/{FILE}/content"
SHA = "1059b4b3a992c8c0534da753fc277c440e4dbee57ccf1bb43b12f836f69a1a77"
FEATURES = ["feno", "fev1", "cat"]
OUTCOMES = ["litre_gain", "cat_gain"]


def people(cache):
    cache.mkdir(exist_ok=True, parents=True)
    path = cache / FILE
    if path.exists():
        content = path.read_bytes()
    else:
        with urlopen(URL, timeout=45) as response:
            content = response.read()
    if hashlib.sha256(content).hexdigest() != SHA:
        raise ValueError("Published budesonide workbook changed")
    if not path.exists():
        path.write_bytes(content)
    d = pd.read_excel(path).rename(
        columns={
            "Case": "id",
            "Smoking history (pack-years)": "packyears",
            "FeNO (ppb)": "feno",
            "FEV1(visit1)": "fev1",
            "FEV1(visit2)": "last_fev1",
            "CAT(visit1)": "cat",
            "CAT(visit2)": "last_cat",
            "%FEV1(visit1)": "pct",
            "%FEV1(visit2)": "last_pct",
        }
    )
    d = d.set_index("id", verify_integrity=True).sort_index()
    assert list(d.index) == list(range(1, 21)) and d.feno.gt(35).all()
    assert (
        d[FEATURES + ["last_fev1", "last_cat", "pct", "last_pct"]].notna().all().all()
    )
    d["litre_gain"] = (d.last_fev1 - d.fev1).round(5)
    d["cat_gain"] = d.cat - d.last_cat
    d["joint"] = d.litre_gain.ge(0.1) & d.cat_gain.ge(2)
    d["fold"] = np.where(d.index == 1, -1, (d.index - 2) % 4)
    return d


def training(d, fold):
    rows = d[d.fold != fold]
    frame = rows[FEATURES + OUTCOMES]
    return frame.to_numpy(float), hashlib.sha256(frame.to_csv().encode()).hexdigest()


def table(df, name, write):
    path = HERE / name
    content = df.to_csv(index=False, float_format="%.17g")
    if write:
        path.write_text(content)
    elif path.read_text() != content:
        raise ValueError(f"Reproduction mismatch: {name}")

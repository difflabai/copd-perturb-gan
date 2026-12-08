"""Read paired clinical measurements from the authors' S1 workbook."""

import hashlib
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
URL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC7505421.1/pone.0238619.s001.xlsx"
SHA = "ec2df60250a239984298c62fcd9fde1670d053a37ee5e0d31f986608b3ea34f9"
FEATURES = ["walk_m", "co2_mmhg", "ipap_mbar"]
CHANGES = ["walk_gain_m", "co2_rise_mmhg"]
SOURCE_COLUMNS = {
    "Baseline_6min": "walk_m",
    "Baseline_CO2": "co2_mmhg",
    "Baseline_IPAP": "ipap_mbar",
    "Follow up_6MIN": "post_walk_m",
    "Follow up_pCO2": "post_co2_mmhg",
    "Follow up_Flo_IPAP": "post_ipap_mbar",
    "Baseline_FiO2_6min": "walk_oxygen",
    "Follow up_FiO2_6min": "post_walk_oxygen",
    "Baseline_CAT": "cat",
    "Follow up_CAT": "post_cat",
}


def people(cache):
    cache.mkdir(parents=True, exist_ok=True)
    path = cache / "paired.xlsx"
    if not path.exists():
        with urlopen(URL, timeout=30) as r:
            payload = r.read()
        if hashlib.sha256(payload).hexdigest() != SHA:
            raise ValueError("Published file changed")
        path.write_bytes(payload)
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Cached file differs from the published workbook")
    d = pd.read_excel(
        path, sheet_name="Raw Data", usecols=list(SOURCE_COLUMNS), na_values=["none"]
    ).rename(columns=SOURCE_COLUMNS)
    assert len(d) == 16
    d.index = pd.Index(np.arange(1, len(d) + 1), name="participant")
    d["fold"] = (d.index - 1) % 4
    d["walk_gain_m"] = d.post_walk_m - d.walk_m
    d["co2_rise_mmhg"] = (d.post_co2_mmhg - d.co2_mmhg).round(6)
    assert d[FEATURES + CHANGES].notna().all().all()
    return d


def training(d, fold):
    frame = d.loc[d.fold != fold, FEATURES + CHANGES]
    assert len(frame) == 12
    return frame.to_numpy(float), hashlib.sha256(frame.to_csv().encode()).hexdigest()


def table(df, name, write):
    result = df.to_csv(index=False, lineterminator="\n", float_format="%.12g")
    path = HERE / name
    if write:
        path.write_text(result)
    elif result != path.read_text():
        raise AssertionError(name)

"""Download the public trial and read outcomes only for the requested participants."""

import hashlib
import os
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
URL = "https://datadryad.org/api/v2/versions/189790/download"
FILES = {
    "seat": (
        "Data_set__",
        "4310505f5efaf504e60f77308018b5e6ebc2f73ac6023d080ab7d01efc09cfcf",
    ),
    "codebook": (
        "README_for_data_set__",
        "b2b03a5846a6f5a61c88617e3e88894a0e38b37dbf583e1ad83e4c198a78f4e3",
    ),
}
X = ["height_difference", "rep_corr_0", "borg_d_e_0"]
Y = ["reps", "dyspnoea", "leg_effort"]
MEASURES = {
    "reps": "rep_corr",
    "dyspnoea": "borg_d_e",
    "leg_effort": "borg_b_e",
    "oxygen_flow": "o2_l",
    "nadir": "spo2_deep",
    "height": "height_chair",
}
BASE = [
    "record_id",
    "group_stratum",
    "rand_result",
    "height_cm",
    "ind_chairheight",
    "angle_kf_standchair",
    "packyears",
    "fev1_liter",
    "fvc_liter",
    "rep_corr_0",
    "borg_d_e_0",
    "o2_l_0",
]


def source(cache):
    cache.mkdir(exist_ok=True, parents=True)
    if any(not (cache / (key + ".csv")).exists() for key in FILES):
        with urlopen(URL, timeout=45) as r, ZipFile(BytesIO(r.read())) as z:
            for key, (start, digest) in FILES.items():
                (name,) = [
                    i
                    for i in z.namelist()
                    if Path(i).name.startswith(start) and i.endswith(".csv")
                ]
                data = z.read(name)
                assert hashlib.sha256(data).hexdigest() == digest
                p = cache / (key + ".csv")
                tmp = p.with_suffix(f".{os.getpid()}.tmp")
                tmp.write_bytes(data)
                tmp.replace(p)
    for k, (_, digest) in FILES.items():
        assert hashlib.sha256((cache / (k + ".csv")).read_bytes()).hexdigest() == digest
    return cache / "seat.csv"


def baseline(cache):
    d = pd.read_csv(source(cache), sep=";", usecols=BASE)
    assert d.record_id.is_unique and len(d) == 49
    order = (
        d.assign(
            h=d.record_id.map(
                lambda i: hashlib.sha256(
                    f"chair-transfer-held-{i}".encode()
                ).hexdigest()
            )
        )
        .sort_values("h")
        .groupby(["group_stratum", "rand_result"])
    )
    d["held"] = (order.cumcount() < order.record_id.transform("size") // 2).reindex(
        d.index
    )
    d["height_difference"] = d.ind_chairheight - 46
    d[X] = d[X].fillna(d.loc[~d.held, X].median())
    return d


def paired(cache, d):
    cols = [f"{name}_{k}" for name in MEASURES.values() for k in (1, 2)]
    keep = set(d.index)
    records = pd.read_csv(
        source(cache),
        sep=";",
        usecols=["record_id", *cols],
        skiprows=lambda i: i > 0 and i - 1 not in keep,
    )
    assert set(records.record_id) == set(d.record_id)
    out = d.merge(records, on="record_id", validate="one_to_one")
    first_adjusted = out.rand_result.eq(1)
    for label, name in MEASURES.items():
        first = out[name + "_1"]
        second = out[name + "_2"]
        out["adjusted_" + label] = first.where(first_adjusted, second)
        out["standard_" + label] = second.where(first_adjusted, first)
        out[label] = out["adjusted_" + label] - out["standard_" + label]
    return out


def inputs(cache):
    d = baseline(cache)
    g = paired(cache, d[~d.held]).dropna(subset=X + Y).sort_values("record_id")
    values = g[X + Y].to_numpy(dtype="<f8")
    digest = hashlib.sha256(
        g.record_id.to_numpy(dtype="<i8").tobytes() + values.tobytes()
    ).hexdigest()
    assert np.isfinite(values).all() and np.all(values.std(axis=0) > 0)
    return values, digest


def save(d, name, write):
    p = HERE / (name + ".csv")
    value = d.to_csv(index=False, float_format="%.12g", lineterminator="\n")
    if write:
        p.write_text(value)
    else:
        assert p.read_text() == value, name

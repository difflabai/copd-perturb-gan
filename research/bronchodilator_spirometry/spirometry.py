"""Read the released NHANES transport files, limiting reserved reads to named columns."""

import hashlib
import os
from pathlib import Path

import numpy as np
import pandas as pd
import pyreadstat
import requests

HERE = Path(__file__).resolve().parent
YEAR = {"E": 2007, "F": 2009, "G": 2011}
FEATURES = ["ratio", "SPXNFVC", "RIDAGEYR", "current"]
GAIN = ["fev1_change", "fvc_change"]
PRE = ["SPXNFVC", "SPXNFEV1", "SPXNQFVC", "SPXNQFV1"]
AFTER = [
    "SPXBFVC",
    "SPXBFEV1",
    "SPXBQFVC",
    "SPXBQFV1",
    "SPXBSTAT",
    "SPXBCMT",
    "SPDBRONC",
]
CHECKS = dict(
    line.split()[::-1] for line in (HERE / "sources.sha256").read_text().splitlines()
)


def download(cache, name, wave):
    file = cache / name
    if not file.exists():
        cache.mkdir(parents=True, exist_ok=True)
        response = requests.get(
            f"https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/{YEAR[wave]}/DataFiles/{name}",
            timeout=60,
        )
        response.raise_for_status()
        if hashlib.sha256(response.content).hexdigest() != CHECKS[name]:
            raise ValueError(f"Unexpected CDC file {name}")
        temp = file.with_suffix(f".{os.getpid()}.tmp")
        try:
            temp.write_bytes(response.content)
            temp.replace(file)
        finally:
            temp.unlink(missing_ok=True)
    if hashlib.sha256(file.read_bytes()).hexdigest() != CHECKS[name]:
        raise ValueError(f"Unexpected CDC file {name}")
    return file


def source(cache, kind, wave, columns):
    file = download(cache, f"{kind}_{wave}.xpt", wave)
    d, _ = pyreadstat.read_xport(file, usecols=["SEQN", *columns], encoding="ascii")
    assert set(d.columns) == {"SEQN", *columns}
    return d.set_index("SEQN", verify_integrity=True)


def cohort(cache, wave, *, follow=False):
    d = source(cache, "SPX", wave, PRE + (AFTER if follow else []))
    d = d.join(source(cache, "DEMO", wave, ["RIDAGEYR", "SDMVSTRA", "SDMVPSU"])).join(
        source(cache, "SMQ", wave, ["SMQ020", "SMQ040"])
    )
    d = d[
        d.RIDAGEYR.between(40, 79)
        & d.SMQ020.eq(1)
        & d.SPXNQFVC.isin(["A", "B"])
        & d.SPXNQFV1.isin(["A", "B"])
        & (10 * d.SPXNFEV1 < 7 * d.SPXNFVC)
    ].copy()
    assert len(d) == {"E": 333, "F": 339, "G": 272}[wave]
    assert d.SPXNFEV1.gt(0).all() and d.SPXNFVC.ge(d.SPXNFEV1).all()
    d["ratio"] = d.SPXNFEV1 / d.SPXNFVC
    d["current"] = d.SMQ040.map({1: 1, 2: 1, 3: 0})
    d["wave"] = wave
    if follow:
        d = d.join(
            source(cache, "MCQ", wave, ["MCQ010", "MCQ035", "MCQ160G", "MCQ160K"])
        )
        d["ab"] = d.SPXBQFV1.isin(["A", "B"]) & d.SPXBQFVC.isin(["A", "B"])
        d["abc"] = d.SPXBQFV1.isin(["A", "B", "C"]) & d.SPXBQFVC.isin(["A", "B", "C"])
        assert d.ab.sum() == {"E": 159, "F": 152, "G": 111}[wave]
        measured = d[d.abc]
        assert (
            measured.SPXBFEV1.gt(0).all()
            and measured.SPXBFVC.ge(measured.SPXBFEV1).all()
        )
        d["fev1_change"] = d.SPXBFEV1 - d.SPXNFEV1
        d["fvc_change"] = d.SPXBFVC - d.SPXNFVC
        d["post_ratio"] = d.SPXBFEV1 / d.SPXBFVC
        d["crossed"] = (10 * d.SPXBFEV1).ge(7 * d.SPXBFVC).where(d.post_ratio.notna())
        for k, base in [("fev1", "SPXNFEV1"), ("fvc", "SPXNFVC")]:
            change = d[k + "_change"]
            d[k + "_response"] = (
                change.ge(200) & (100 * change).ge(12 * d[base])
            ).where(change.notna())
    return d


def training(cache):
    dev = pd.concat(
        [cohort(cache, w, follow=True) for w in "EF"], verify_integrity=True
    )
    d = dev[dev.ab].copy()
    d[FEATURES] = d[FEATURES].fillna(d[FEATURES].median())
    raw = d[FEATURES + GAIN].to_numpy(float)
    assert len(d) == 311 and np.isfinite(raw).all()
    digest = hashlib.sha256(
        raw.astype("<f8").tobytes() + d.index.to_numpy("<i8").tobytes()
    ).hexdigest()
    return d, raw, digest


def table(data, name, write):
    path = HERE / name
    csv = data.to_csv(index=False, float_format="%.12g", lineterminator="\n")
    if write:
        path.write_text(csv)
    elif path.read_text() != csv:
        raise ValueError(f"Reproduced output differs from {name}")

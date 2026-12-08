"""Read paired supervised walking assessments in their randomized order."""

import hashlib
import os
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd
from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
STEM = "Accompanied_versus_unaccompanied_walking_for_continuous_SpO2_measurement_during_6MWT_in_COPD"
DATA = f"Data_set_{STEM}.csv"
BOOK = f"README_for_data_set_{STEM}.xlsx"
SHA = {
    DATA: "eb2f703d695a68f56207dcb8d0dc24a7d6886f1be74aa5963e43cf68a74bd862",
    BOOK: "002ec6a73e3a763b06952bc19a2e27675e7cac11e3cfe1edc320c80f5f33efe7",
}
FEATURES = ["first_start", "first_end", "fev1_pct"]


def source(cache, name):
    path = cache / name
    if not path.exists():
        cache.mkdir(exist_ok=True, parents=True)
        url = f"https://zenodo.org/api/records/4768528/files/{name}/content"
        with urlopen(url, timeout=45) as stream:
            payload = stream.read()
        if hashlib.sha256(payload).hexdigest() != SHA[name]:
            raise ValueError("Published file changed")
        tmp = path.with_suffix(f".{os.getpid()}.tmp")
        try:
            tmp.write_bytes(payload)
            tmp.replace(path)
        finally:
            tmp.unlink(missing_ok=True)
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA[name]:
        raise ValueError("Source hash mismatch")
    return path


def codebook(cache):
    w = load_workbook(source(cache, BOOK), read_only=True, data_only=True)
    try:
        rows = [
            " ".join(str(v) for v in row if v is not None) for row in w.active.values
        ]
    finally:
        w.close()
    assert any("0= 6MWTwithout then 6MWTwith" in s for s in rows)
    assert any("0= no; 1=yes" in s and "oxygen usage" in s for s in rows)


def people(cache):
    codebook(cache)
    src = pd.read_csv(source(cache, DATA), sep=";", encoding="latin1").set_index(
        "record_id", verify_integrity=True
    )
    d = src[
        [
            "elig_random_result",
            "smwt_o2_yes_no",
            "smwt_o2_dose",
            "lufu_fev1-per-pred",
            "smopy_cigarettes",
        ]
    ].copy()
    d.columns = ["accompanied_first", "oxygen", "litres_min", "fev1_pct", "packyears"]
    assert len(d) == 49 and d.oxygen.sum() == 21
    for col in [
        "spo2_start",
        "spo2_end",
        "spo2_nadir",
        "spo2_artefact_n",
        "spo2_artefact_sec",
        "distance",
        "borg_dysp_start",
        "borg_dysp_end",
    ]:
        a = pd.to_numeric(src["smwt_with_" + col], errors="raise")
        u = pd.to_numeric(src["smwt_without_" + col], errors="raise")
        key = col.removeprefix("spo2_")
        for period, v in [
            ("first", np.where(d.accompanied_first, a, u)),
            ("second", np.where(d.accompanied_first, u, a)),
        ]:
            d[f"{period}_{key}"] = v
    assert (
        set(d.accompanied_first) == {0, 1}
        and d[FEATURES + ["second_nadir"]].notna().all().all()
    )
    room = d[d.oxygen == 0].index
    order = sorted(
        room, key=lambda i: hashlib.sha256(f"room-air-walk-v1|{i}".encode()).digest()
    )
    d["fold"] = -1
    d.loc[order, "fold"] = np.arange(len(order)) % 4
    return d.sort_index()


def training(d, fold):
    r = d[(d.oxygen == 0) & (d.fold != fold)]
    raw = r[[*FEATURES, "second_nadir"]].to_numpy(float)
    digest = hashlib.sha256(
        r.index.to_numpy("<i8").tobytes() + raw.astype("<f8").tobytes()
    ).hexdigest()
    assert len(r) == 21
    return raw, digest


def save(frame, name, write):
    data = frame.to_csv(index=False, lineterminator="\n", float_format="%.12g").encode()
    path = HERE / name
    if write:
        path.write_bytes(data)
    elif path.read_bytes() != data:
        raise ValueError(f"Cannot reproduce {name}")

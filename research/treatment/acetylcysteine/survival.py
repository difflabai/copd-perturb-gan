"""Read the public tables by endpoint and build product-limit curves."""

import hashlib
import os
import urllib.request
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd

HERE = Path(__file__).resolve().parent
SOURCE = "41467_2024_51079_MOESM4_ESM.xlsx"
URL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC11442465.1/" + SOURCE
SHA = "026cbe9b901adbbd1219c4ae9833033d097b75c2dceff6787873620af757d917"
HORIZONS = (365, 700)
BLOCKS = {"treated": 4, "all": 0, "severe": 8, "withdrawal": 0}
COUNTS = {"withdrawal": (484, 484), "episodes": (460, 464)}
ARMS = ("placebo", "NAC")


def workbook():
    path = Path(os.environ["NAC"]) / SOURCE
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(URL, timeout=60) as f:
            raw = f.read()
        if hashlib.sha256(raw).hexdigest() != SHA:
            raise ValueError("Mismatched workbook")
        path.write_bytes(raw)
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Source changed")
    return openpyxl.load_workbook(path, read_only=True, data_only=True)


def read_time(label="treated"):
    i = BLOCKS[label]
    w = workbook()
    withdrawal = label == "withdrawal"
    n = 1 if withdrawal else 2
    sheet = w["Supplementary Figure " + str(n)]
    values = sheet.iter_rows(min_row=n, min_col=i + 1, max_col=i + 3, values_only=True)
    header = next(values)
    if header[1:] != ("N-acetylcysteine 1200mg", "Placebo"):
        raise ValueError("Arm header changed")
    rows = []
    for number, (day, active, placebo) in enumerate(values, start=n + 1):
        if (active is None) == (placebo is None):
            raise ValueError("Expected exactly one arm")
        flag = int(active is not None)
        event = active if flag else placebo
        if (
            event not in (0, 1)
            or not isinstance(day, (float, int))
            or not np.isfinite(day)
            or day < 0
            or day != int(day)
        ):
            raise ValueError("Invalid outcome coding")
        rows.append((number, flag, int(day), int(event)))
    w.close()
    data = pd.DataFrame(rows, columns=["row", "arm", "day", "event"])
    if (
        tuple(np.bincount(data.arm))
        != COUNTS["withdrawal" if withdrawal else "episodes"]
    ):
        raise ValueError("Unexpected arm sizes")
    return data


def hashed(rows, prefix):
    return np.array(
        [hashlib.sha256((prefix + str(r)).encode()).hexdigest() for r in rows]
    )


def split(data):
    if not data.row.is_unique or set(data.arm) != {0, 1}:
        raise ValueError("One row per person and both arms required")
    assigned = np.full(len(data), -1, dtype=int)
    for a in (0, 1):
        ii = np.flatnonzero(data.arm == a)
        order = np.argsort(hashed(data.row.iloc[ii], "nac12|"))
        assigned[ii[order]] = np.arange(len(ii)) % 3
    return assigned


def training(data, fold, size):
    if size not in {"full", "half"} or fold not in range(3):
        raise ValueError("Unsupported fold or sample size")
    inside = split(data) != fold
    if size == "half":
        for arm in (0, 1):
            ix = np.flatnonzero(inside & data.arm.eq(arm).to_numpy())
            order = np.argsort(hashed(data.row.iloc[ix], "nac-half|"))
            inside[ix[order[len(ix) // 2 :]]] = False
    return data.loc[inside].copy().reset_index(drop=True)


def km(day, event, weights=None):
    day = np.asarray(day)
    event = np.asarray(event)
    w = np.ones(len(day)) if weights is None else np.asarray(weights, dtype=float)
    if (
        not len(day)
        or len(w) != len(day)
        or w.min() < 0
        or w.sum() <= 0
        or not np.isfinite(w).all()
        or not np.isin(event, [0, 1]).all()
        or not np.isfinite(day).all()
        or min(day) < 0
    ):
        raise ValueError("Invalid times or weights")
    use = w > 0
    time, ix = np.unique(day[use], return_inverse=True)
    risk = np.bincount(ix, weights=w[use])[::-1].cumsum()[::-1]
    fail = np.bincount(ix, weights=w[use] * event[use])
    if np.any(fail > risk + 1e-9) or np.any(np.diff(risk) > 1e-9):
        raise ValueError("Invalid risk set")
    s = np.cumprod(1 - np.clip(fail / risk, 0, 1))
    return time, s


def lookup(curve, t, left=False):
    time, s = curve
    return np.r_[1.0, s][np.searchsorted(time, t, side="left" if left else "right")]


def metrics(curve):
    t, s = curve
    rm = {}
    for tau in HORIZONS:
        take = t < tau
        dt = np.diff(np.r_[0, t[take], tau])
        rm[f"days{tau}"] = np.r_[1.0, s[take]] @ dt
        rm[f"risk{tau}"] = 1 - lookup(curve, tau)
    return rm


def save(name, frame, write):
    path = HERE / name
    text = frame.to_csv(index=False, lineterminator="\n", float_format="%.17g")
    if write:
        path.write_text(text)
    elif text != path.read_text():
        raise ValueError("Replay differs for " + name)

"""Read the author-deposited workbook with follow-up restricted by recruitment code."""

import hashlib
import os
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd
from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
URL = "https://ndownloader.figshare.com/files/65107227"
SHA = "455285ce2e89479b59cce63d1198bfd4e07b7f6a2455b6cbabea3dfd4bed1449"
ARMS = ("AMB", "NAC")
FEATURES = ["age", "day0", "night0", "cat0"]
TARGETS = ["cough_gain", "cat_gain"]


def source(cache):
    path = cache / "trial.xlsx"
    if not path.exists():
        cache.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(f".{os.getpid()}.tmp")
        try:
            with urlopen(URL, timeout=45) as stream:
                tmp.write_bytes(stream.read())
            assert hashlib.sha256(tmp.read_bytes()).hexdigest() == SHA
            tmp.replace(path)
        finally:
            tmp.unlink(missing_ok=True)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA
    return path


def patients(cache, stage):
    if stage not in ("training", "baseline", "scoring"):
        raise ValueError(stage)
    book = load_workbook(source(cache), read_only=True, data_only=True)
    rows = []
    try:
        clinical = book["Characteristic"].iter_rows(min_row=2, max_col=12)
        outcome = book["Outcome"].iter_rows(min_row=4, max_col=12)
        for c, o in zip(clinical, outcome, strict=False):
            number = c[0].value
            if not isinstance(number, int):
                continue
            assert number == o[0].value
            if (
                stage == "training"
                and number > 26
                or stage == "baseline"
                and number <= 26
            ):
                continue
            pid = f"P{number:02d}"
            assert pid == c[1].value == o[1].value
            r = {
                "id": pid,
                "age": c[4].value,
                "day0": o[3].value,
                "night0": o[4].value,
                "cat0": o[9].value,
            }
            if stage != "baseline":
                arm, status = c[2].value, c[11].value
                assert arm == o[2].value and arm in ARMS
                r.update(
                    arm=arm,
                    status=status,
                    smoking=c[5].value,
                    sex=c[3].value,
                    day15=o[5].value,
                    night15=o[6].value,
                    cat30=o[10].value,
                    sheet_day_change=o[7].value,
                    sheet_night_change=o[8].value,
                    sheet_cat_change=o[11].value,
                )
            if stage == "scoring":
                r.update(
                    adherence=c[7].value, medications=c[8].value, remaining=c[9].value
                )
            rows.append(r)
    finally:
        book.close()
    frame = pd.DataFrame(rows).sort_values("id").reset_index(drop=True)
    assert len(frame) == (52 if stage == "scoring" else 26) and frame.id.is_unique
    assert frame[FEATURES].notna().all().all()
    if stage != "baseline":
        fields = [
            "day15",
            "night15",
            "cat30",
            "sheet_day_change",
            "sheet_night_change",
            "sheet_cat_change",
        ]
        frame[fields] = frame[fields].apply(pd.to_numeric, errors="coerce")
        frame["day_gain"] = frame.day0 - frame.day15
        frame["night_gain"] = frame.night0 - frame.night15
        frame["cough_gain"] = (frame.day_gain + frame.night_gain) / 2
        frame["cat_gain"] = frame.cat0 - frame.cat30
        frame["complete"] = frame.status.eq("Completed") & frame[TARGETS].notna().all(
            axis=1
        )
        frame["success"] = (
            frame.complete & frame.cough_gain.ge(1) & frame.cat_gain.ge(2)
        )
    return frame


def inputs(d):
    selected = d.loc[d.complete].sort_values("id")
    raw = selected[[*FEATURES, *TARGETS]].to_numpy(float)
    assert np.all(raw.std(0) > 0) and np.isfinite(raw).all()
    ids = "\n".join(selected.id).encode()
    digest = hashlib.sha256(ids + raw.astype("<f8").tobytes()).hexdigest()
    return raw, digest


def save(frame, name, write):
    content = frame.to_csv(index=False, float_format="%.12g", lineterminator="\n")
    path = HERE / name
    if write:
        path.write_text(content)
    else:
        assert path.read_text() == content, name

"""Read the authors' original cells, exposing follow-up only for the requested split."""

import hashlib
import os
from pathlib import Path
from urllib.request import Request, urlopen

import numpy as np
import pandas as pd
from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
NAME = "minimal_data_post_hoc_study.xlsx"
URL = "https://vbn.aau.dk/ws/portalfiles/portal/313527765/" + NAME
SHA = "aaa67e0c4fec9857cd7ab48f16a7c07ca50b807529a3e783680d48a2e8b2ad17"
ARMS = ("HF", "LTOT")
FEATURES = ["log_prior_admissions", "log_prior_days"]


def source(cache):
    cache.mkdir(exist_ok=True, parents=True)
    file = cache / NAME
    if not file.exists():
        temp = file.with_suffix(f".{os.getpid()}.tmp")
        try:
            request = Request(
                URL, headers={"User-Agent": "research-reproducibility/1.0"}
            )
            with urlopen(request, timeout=60) as stream:
                temp.write_bytes(stream.read())
            assert hashlib.sha256(temp.read_bytes()).hexdigest() == SHA
            temp.replace(file)
        finally:
            temp.unlink(missing_ok=True)
    assert hashlib.sha256(file.read_bytes()).hexdigest() == SHA
    return file


def patients(cache, stage):
    if stage not in {"training", "baseline", "scoring"}:
        raise ValueError(stage)
    book = load_workbook(source(cache), data_only=True)
    rows = []
    try:
        for sheet in book:
            active = sheet.title != "controls(appendix)"
            for row in range(2, sheet.max_row + 1):
                prior_exa, admissions, days = (5, 7, 8) if active else (2, 4, 5)
                rows.append(
                    {
                        "id": sheet.cell(row, 1).value.strip(),
                        "arm": "HF" if active else "LTOT",
                        "prior_exa": sheet.cell(row, prior_exa).value,
                        "prior_admissions": sheet.cell(row, admissions).value,
                        "prior_days": sheet.cell(row, days).value,
                        "sheet": sheet.title,
                        "row": row,
                    }
                )
        d = pd.DataFrame(rows).sort_values(["arm", "id"]).reset_index(drop=True)
        assert (
            len(d) == 200 and d.id.is_unique and (d.groupby("arm").size() == 100).all()
        )
        keyed = d.id.map(
            lambda i: hashlib.sha256(("high-flow-v17-" + i).encode()).hexdigest()
        )
        rank = keyed.groupby(d.arm).rank().astype(int)
        d["held"] = rank.mod(2).eq(0)
        if stage != "scoring":
            d = d.loc[d.held.eq(stage == "baseline")].copy()
        for feature, column in zip(
            FEATURES, ["prior_admissions", "prior_days"], strict=True
        ):
            assert d[column].notna().all() and d[column].ge(0).all()
            d[feature] = np.log1p(d[column])
        if stage != "baseline":
            for idx, r in d.iterrows():
                s = book[r.sheet]
                active = r.arm == "HF"
                for column, position in zip(
                    ["exa", "admissions", "days"],
                    [6, 9, 10] if active else [3, 6, 7],
                    strict=True,
                ):
                    d.loc[idx, column] = s.cell(r.row, position).value
                if active:
                    d.loc[idx, "device_days"] = s.cell(r.row, 4).value
            for column in ["exa", "admissions", "days", "device_days"]:
                d[column] = pd.to_numeric(d[column], errors="raise")
                assert d[column].dropna().ge(0).all()
            d["complete"] = d.admissions.notna()
            d["admitted"] = d.admissions.gt(0).astype(float).where(d.complete)
    finally:
        book.close()
    return d.drop(columns=["sheet", "row"]).reset_index(drop=True)


def inputs(group):
    selected = group.loc[group.complete].sort_values("id")
    raw = selected[[*FEATURES, "admitted"]].to_numpy(float)
    assert np.all(raw.std(0) > 0) and np.isfinite(raw).all()
    ids = "\n".join(selected.id).encode()
    return raw, hashlib.sha256(ids + raw.astype("<f8").tobytes()).hexdigest()


def save(frame, name, write):
    path = HERE / name
    content = frame.to_csv(index=False, float_format="%.12g", lineterminator="\n")
    if write:
        path.write_text(content)
    else:
        assert path.read_text() == content, name

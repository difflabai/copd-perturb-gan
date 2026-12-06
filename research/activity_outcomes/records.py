"""Read the versioned participant workbook and construct the study outcomes."""

import hashlib
import os
import tempfile
from pathlib import Path
from urllib.request import Request, urlopen

import pandas as pd

SOURCE = "https://vbn.aau.dk/ws/portalfiles/portal/313527765/minimal_data_post_hoc_study.xlsx"
SHA256 = "aaa67e0c4fec9857cd7ab48f16a7c07ca50b807529a3e783680d48a2e8b2ad17"
FILENAME = "activity-nasal.xlsx"
FEATURES = ["prev_admissions", "prev_days"]
GROUPED = False


def decode(path):
    sheets = pd.read_excel(path, sheet_name=None, engine="openpyxl")
    rows = []
    for sheet, arm in [
        ("2+exa prior to study", 1),
        ("0-1 exa prior to study", 1),
        ("controls(appendix)", 0),
    ]:
        d = sheets[sheet]
        # The two active sheets add device start, stop and treatment days before these six outcomes.
        raw = d.iloc[:, -6:].copy()
        raw.columns = [
            "prior_exac",
            "attacks",
            "prev_admissions",
            "prev_days",
            "admissions",
            "days",
        ]
        if raw.drop(columns="prior_exac").isna().any().any() or (raw < 0).any().any():
            raise ValueError("Invalid event counts")
        rows.append(
            raw.assign(
                person=d.iloc[:, 0], arm=arm, event=raw.admissions.gt(0).astype(int)
            )
        )
    data = pd.concat(rows, ignore_index=True)
    if data.person.duplicated().any() or list(data.arm.value_counts()) != [100, 100]:
        raise ValueError("Unexpected trial arm counts")
    return data


def participants():
    cache = Path(
        os.environ.get(
            "PARTICIPANT_SOURCE_CACHE",
            Path.home() / ".cache/difflab-participant-outcomes",
        )
    )
    cache.mkdir(parents=True, exist_ok=True)
    path = cache / FILENAME
    if not path.exists():
        request = Request(
            SOURCE, headers={"User-Agent": "difflab-copd/1.0 (public dataset replay)"}
        )
        with urlopen(request, timeout=60) as response:
            content = response.read()
        if hashlib.sha256(content).hexdigest() != SHA256:
            raise ValueError("Publisher file has changed")
        with tempfile.NamedTemporaryFile(dir=cache, delete=False) as tmp:
            tmp.write(content)
        os.replace(tmp.name, path)
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Invalid cached workbook")
    data = decode(path)
    if data.person.duplicated().any() or data.person.isna().any():
        raise ValueError("Expected unique people")

    def key(value):
        return hashlib.sha256(
            ("activity-outcomes-v17/" + str(value)).encode()
        ).hexdigest()

    data["key"] = data.person.map(key)
    data = data.sort_values("key").reset_index(drop=True)
    if GROUPED:
        if data.block.isna().any():
            raise ValueError("Missing ID prefix")
        sizes = data.block.value_counts().to_dict()
        totals = [0, 0]
        fold = {}
        for block in sorted(sizes, key=lambda b: (-sizes[b], key(b))):
            half = int(totals[0] > totals[1])
            fold[block] = half
            totals[half] += sizes[block]
        data["fold"] = data.block.map(fold)
    else:
        data["fold"] = data.groupby("arm").cumcount() % 2
        data["block"] = data.key
    return data

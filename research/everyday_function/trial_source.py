"""Read the public trial file and preserve one record per participant."""

import hashlib
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import Request, urlopen

import pandas as pd

URL = "https://ndownloader.figshare.com/files/30736376"
FILENAME = "imt-balance.xlsx"
SHA256 = "6cfa2485cb6c7a27899a359a3c6c84178beac71c8adc77687cb7ca797493c615"
LOW = 0
HIGH = 100
ACTIVE = "IMT plus endurance"
CONTROL = "endurance alone"
PRIMARY_UNIT = "balance confidence points"
SECONDARY_UNIT = "six-minute walk distance in metres"

RANDOMIZED = {ACTIVE: 17, CONTROL: 18}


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
        with urlopen(
            Request(URL, headers={"User-Agent": "study-reproduction"}), timeout=45
        ) as resp:
            raw = resp.read()
        if hashlib.sha256(raw).hexdigest() != SHA256:
            raise ValueError("Unexpected downloaded trial file")
        with NamedTemporaryFile(dir=cache, delete=False) as tmp:
            tmp.write(raw)
        os.replace(tmp.name, path)
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Trial file checksum mismatch")
    data = read_trial(path)
    if data.index.has_duplicates or data.index.hasnans or data.arm.isna().any():
        raise ValueError("Missing or duplicate participant or group")
    for field in data.columns.drop("arm"):
        data[field] = pd.to_numeric(data[field], errors="raise")
    for field in ["baseline", "outcome"]:
        if not data[field].dropna().between(LOW, HIGH).all():
            raise ValueError(f"{field} outside rating scale")
    data["key"] = [
        hashlib.sha256(f"everyday-function-v17/{i}".encode()).hexdigest()
        for i in data.index
    ]
    data = data.sort_values("key")
    data["fold"] = data.groupby("arm").cumcount() % 2
    return data


def read_trial(path):
    raw = pd.read_excel(path, sheet_name="Feuil1", header=None)
    groups = []
    for offset, arm, marker in [
        (0, ACTIVE, "Experimental group"),
        (21, CONTROL, "Control group"),
    ]:
        if not str(raw.iloc[offset, 0]).startswith(marker):
            raise ValueError("Unexpected group heading")
        table = raw.iloc[offset + 2 : offset + 18].copy()
        table.columns = raw.iloc[offset + 1].astype(str).str.strip()
        identifiers = table["SUBJECTS"].astype(str).str.strip()
        if identifiers.nunique() != 16:
            raise ValueError("Invalid study IDs within arm")
        group = pd.DataFrame(
            {
                "arm": arm,
                "baseline": table["ABC pre"],
                "outcome": table["ABC post"],
                "secondary": table["6MWT post"],
                "walk_baseline": table["6MWT pre"],
            }
        )
        group.index = arm + "/" + identifiers
        groups.append(group)
    return pd.concat(groups)

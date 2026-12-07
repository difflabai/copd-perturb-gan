"""Read the COPD subset of Supplemental Figure 3 and verify saved artifacts."""

import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
ARMS = ("face", "no_fan")


def record(path, data, write):
    payload = json.dumps(data, indent=2, allow_nan=False) + "\n"
    if write:
        path.parent.mkdir(exist_ok=True)
        path.write_text(payload)
    elif path.read_text() != payload:
        raise ValueError(f"Result differs in {path.name}")


def arm_data(arm):
    raw = (ROOT / "sources" / f"{arm}.json").read_bytes()
    rows = json.loads(raw)
    ids = [r["figure_id"] for r in rows]
    if len(set(ids)) != len(ids) or len(ids) != {"face": 12, "no_fan": 7}[arm]:
        raise ValueError("Unexpected participant IDs")
    gain = np.array([r["endurance_gain_percent"] >= 34 for r in rows], dtype=int)
    relief = np.array([r["borg_relief"] for r in rows], dtype=int)
    totals = np.bincount(gain, minlength=2)
    events = np.bincount(gain[relief == 1], minlength=2)
    return totals, events, hashlib.sha256(raw).hexdigest()

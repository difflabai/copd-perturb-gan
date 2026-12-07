"""Verified development-trial counts for post-discharge ventilation."""

import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
CONDITIONS = ("NIV", "usual care")


def counts():
    raw = (ROOT / "rescue.json").read_bytes()
    study = json.loads(raw)
    totals = np.asarray(study["randomized"])
    deaths = np.asarray(study["dead_365"])
    if (
        study["arms"] != list(CONDITIONS)
        or totals.shape != (2,)
        or not np.array_equal(deaths, np.sum(study["deaths_in_flow_diagram"], axis=1))
        or np.any(deaths > totals)
    ):
        raise ValueError("Invalid RESCUE mortality totals")
    return totals, deaths, hashlib.sha256(raw).hexdigest()


def record(path, data, write):
    content = json.dumps(data, indent=2, allow_nan=False) + "\n"
    if write:
        path.parent.mkdir(exist_ok=True)
        path.write_text(content)
    elif path.read_text() != content:
        raise ValueError(f"Replay differs at {path.name}")

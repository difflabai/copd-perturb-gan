"""Published six-month marginal risks, paired by endpoint and randomized assignment."""

import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
STUDIES = ("golnik", "minnesota", "garland")
CONDITIONS = ("copd_control", "copd_program", "all_control", "all_program")


def record(path, value, write):
    content = json.dumps(value, indent=2, allow_nan=False) + "\n"
    if write:
        path.parent.mkdir(exist_ok=True)
        path.write_text(content)
    elif path.read_text() != content:
        raise ValueError(f"Stored record differs in {path.name}")


def read_source(study):
    raw = (ROOT / "sources" / f"{study}.json").read_bytes()
    source = json.loads(raw)
    if source["study"] != study or source["order"] != list(CONDITIONS):
        raise ValueError("Source labels or order differ")
    risks = (
        np.array(source["people_readmitted"]) / np.tile(source["arm_sizes"], 2)
        if "people_readmitted" in source
        else np.array(source["percent_readmitted"]) / 100
    )
    if (
        risks.shape != (4,)
        or not np.all((0 <= risks) & (risks <= 1))
        or np.any(risks[:2] > risks[2:])
    ):
        raise ValueError("Invalid readmission risks")
    return risks, hashlib.sha256(raw).hexdigest()


def training_data(held):
    sources = [s for s in STUDIES if s != held]
    if held not in STUDIES or len(sources) != 2:
        raise ValueError("Expected two independent development studies")
    events = np.zeros(len(CONDITIONS), dtype=int)
    digests = {}
    for source in sources:
        risks, digests[source] = read_source(source)
        events += np.rint(10000 * risks).astype(int)
    return np.full(len(CONDITIONS), 10000 * len(sources)), events, digests

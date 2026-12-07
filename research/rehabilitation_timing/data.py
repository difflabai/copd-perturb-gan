"""Source counts for the two direct outpatient timing comparisons."""

import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
STUDIES = ("gentofte", "leicester")
CONDITIONS = ("early", "delayed")
STAGES = {"offer": "analysed", "start": "started"}


def read_source(name):
    raw = (ROOT / "sources" / f"{name}.json").read_bytes()
    data = json.loads(raw)
    counts = np.array(
        [data[k] for k in ("completed", "started", "analysed", "assigned")]
    )
    if (
        data["study"] != name
        or data["arms"] != list(CONDITIONS)
        or counts.shape != (4, 2)
        or counts.dtype.kind not in "iu"
        or np.any(counts < 0)
        or np.any(counts[1:] < counts[:-1])
    ):
        raise ValueError(f"Invalid participant flow for {name}")
    return data, hashlib.sha256(raw).hexdigest()


def training_data(held, stage):
    if held not in STUDIES:
        raise ValueError("Unknown held-out study")
    (source,) = (s for s in STUDIES if s != held)
    data, digest = read_source(source)
    return np.array(data[STAGES[stage]]), np.array(data["completed"]), {source: digest}


def record(path, value, write):
    content = json.dumps(value, indent=2, allow_nan=False) + "\n"
    if write:
        path.parent.mkdir(exist_ok=True)
        path.write_text(content)
    elif path.read_text() != content:
        raise ValueError(f"Replay differs at {path}")

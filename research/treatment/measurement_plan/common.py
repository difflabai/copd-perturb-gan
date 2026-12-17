"""Read the three pinned public checkouts, one disease per process."""

import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PINS = {
    "copd": "d5caea571bd8e64ea7fa8321e7cc7403ba2462f5",
    "alz": "c727871be190da749b9c355735b2acadae188bf6",
    "osteo": "f475e8cd5598fa8807d22df78474b14e924cec10",
}
SLUGS = {
    "copd": "copd-perturb-gan",
    "osteo": "osteoporosis-perturb-gan",
    "alz": "alz-perturb-gan",
}
VARIABLES = {"copd": "LUNG", "osteo": "BONE", "alz": "NEURON"}
LABELS = {"copd": "COPD", "osteo": "Osteoporosis", "alz": "Alzheimer’s"}
MODELS = [
    "Median",
    "Mean",
    "Direct ridge",
    "Full ridge",
    "ParticleGAN 22",
    "ParticleGAN 251",
]
SEEDS = MODELS[-2:]
KEYS = ["disease", "key"]
PAIR = ["key", "low", "high"]
MISSING = "Too little data"
SHORT = "Fell short"
HEAD = "Rank "
BUDGET = 10


def load(path, **options):
    return pd.read_csv(
        path,
        keep_default_na=False,
        na_values=[""],
        float_precision="round_trip",
        low_memory=False,
        **options,
    )


def scope(d):
    return Path(os.environ[VARIABLES[d]]).resolve() / "research" / "treatment"


def source(d):
    base = scope(d)
    sys.path.insert(0, str(base / "paired_levels"))
    import make
    from fixed import STUDY

    if STUDY != d or make.HERE.parent != base:
        raise ValueError("Do not mix per-project analysis code in one interpreter")
    return base, make


def publish(name, value, check):
    out = HERE / name
    if isinstance(value, pd.DataFrame):
        b = value.to_csv(
            index=False, lineterminator="\n", float_format="%.17g"
        ).encode()
    elif isinstance(value, str):
        b = value.encode()
    else:
        b = (
            json.dumps(
                value, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False
            )
            + "\n"
        ).encode()
    if check:
        if out.read_bytes() != b:
            raise ValueError(f"Stale {name}")
    else:
        out.parent.mkdir(exist_ok=True, parents=True)
        out.write_bytes(b)


def fingerprint(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def keymerge(a, b, keys):
    v = a.merge(b, on=keys, how="outer", validate="1:1", indicator=True)
    if not v._merge.eq("both").all():
        raise ValueError("Incomplete match")
    return v.drop(columns="_merge")


def same(a, b):
    np.testing.assert_allclose(a, b, atol=1e-12, rtol=0, equal_nan=True)

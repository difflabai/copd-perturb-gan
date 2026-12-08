"""Read the public five-hospital cohort and keep Kameda endpoints out of fitting."""

import hashlib
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
URL = "https://zenodo.org/records/4978012/files/pneumocopd_analysis_dryad-2.csv?download=1"
SHA = "d8d0eea2dcde8860ee1c0b0a4fffd3298a8dcf42f5c139a636e1467eff3dce39"
FEATURES = ["age", "gender", "adl", "wheeze", "bun", "rr", "ams", "hr", "hot"]
BINARY = ["gender", "adl", "wheeze", "ams", "hot"]
GROUPS = ["early", "delayed"]


def source(cache):
    path = cache / "source.csv"
    if not path.exists():
        cache.mkdir(exist_ok=True, parents=True)
        with urlopen(URL, timeout=60) as response:
            payload = response.read()
        assert hashlib.sha256(payload).hexdigest() == SHA
        path.write_bytes(payload)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA
    return path


def cohort(path):
    base = pd.read_csv(
        path, usecols=["id", "hospital", *FEATURES], na_values=["ND", "NE"]
    )
    assert base.id.is_unique and base.hospital.eq(1).sum() == 534 and len(base) == 1237
    for col in FEATURES:
        base[col] = pd.to_numeric(base[col], errors="raise")
    base[FEATURES] = base[FEATURES].fillna(
        base.loc[base.hospital.ne(1), FEATURES].median()
    )
    assert base[FEATURES].notna().all().all()
    return base


def endpoints(path, base, *, development_only):
    # Filter the source at read-time before parsing outcomes from the held hospital.
    keep = set(base.index[base.hospital.ne(1)])
    select = (lambda i: i > 0 and i - 1 not in keep) if development_only else None
    cols = ["id", "stability", "time_to_stability"]
    if not development_only:
        cols += [
            "steroid",
            "hospitalization",
            "discharge",
            "death",
            "intubation",
            "non_informative_cencoring",
        ]
    end = pd.read_csv(path, usecols=cols, skiprows=select)
    assert end.stability.isin([0, 1]).all() and end.time_to_stability.ge(0).all()
    end["delayed"] = ~(end.stability.eq(1) & end.time_to_stability.le(3))
    frame = base.merge(end, on="id", validate="one_to_one")
    assert len(frame) == (703 if development_only else 1237)
    return frame


def sample(dev, group):
    raw = dev.loc[dev.delayed.eq(group == "delayed"), FEATURES].to_numpy(dtype=float)
    assert np.all(raw.std(axis=0) > 0)
    return raw, hashlib.sha256(raw.astype("<f8").tobytes()).hexdigest()


def save(frame, name, write):
    contents = frame.to_csv(index=False, float_format="%.12g", lineterminator="\n")
    path = HERE / name
    if write:
        path.write_text(contents)
    else:
        assert path.read_text() == contents, name

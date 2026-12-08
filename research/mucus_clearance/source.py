"""Load previously verified donor measurements with their original biological units."""

import hashlib
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "cftr_airway_function"
SOURCES = ("basal", "drug_current", "bead_velocity")
HEALTHY = 16.55
CUTS = (0.25, 0.50, 0.75)
FILES = {
    "donors.csv": "b5231af287c0ff102b1fba7afc6f884747afa2fb8ea51252c5d49f84c7d7db4b",
    "measured.csv": "e6fce958193446064d1cca494622007c203d8a91203372fcfcdd85ce74d9f276",
    "second_assay/mucus_pairs.csv": "8c98bec274c8657764d9f2962046427e3c9b625a7b55b8bce4e5280038163558",
}


def dataset(name):
    path = PARENT / name
    assert hashlib.sha256(path.read_bytes()).hexdigest() == FILES[name]
    return pd.read_csv(path)


def values(source):
    if source == "basal":
        series = dataset("donors.csv").set_index("donor").baseline_current
    elif source == "drug_current":
        data = dataset("measured.csv").query("drug=='ivacaftor'").set_index("donor")
        series = data.current - data.vehicle
    elif source == "bead_velocity":
        series = dataset("second_assay/mucus_pairs.csv").set_index("donor").ivacaftor
    else:
        raise ValueError(source)
    assert (
        series.index.is_unique
        and len(series) == {"basal": 7, "drug_current": 4, "bead_velocity": 5}[source]
    )
    return series.to_numpy(dtype=float)[:, None]


def csv_file(frame, name, write):
    path = HERE / name
    data = frame.to_csv(index=False, float_format="%.11g", lineterminator="\n").encode()
    if write:
        path.write_bytes(data)
    elif path.read_bytes() != data:
        raise ValueError(f"Unexpected {name}")

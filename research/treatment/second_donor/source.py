"""Read the complete paired sheet. Preserve row IDs and source labels."""

import argparse
import os
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ROUND = ROOT.parent / "rounds/2026-12-17-second-donor"
BONE = Path(os.environ["BONE"]) / "research/treatment"
LIB = BONE / "formation_library"
sys.path.insert(0, str(LIB))
import library
from library import stamp

SHA = "5af0b1a07ccc12df5507c071bb1b0b1ee1c8106402d749ba28ff14336136afad"


def read(file, **kw):
    return library.read(HERE / file, **kw)


def emit(file, t, check=False):
    library.emit(HERE / file, t, check)


def entries():
    z = read("../cell_checks/donors.csv")
    if (
        len(z) != 1277
        or not z.entry.is_unique
        or not np.isfinite(z[["donor1", "donor2a"]]).all().all()
    ):
        raise ValueError("Source panel")
    if set(z.donor1_row) | set(z.donor2a_row) != set(range(2, 2556)):
        raise ValueError("Missing source rows")
    return z.sort_values("entry").reset_index(drop=True)


def verify(workbook):
    if stamp(workbook) != SHA:
        raise ValueError("Source workbook")
    df = pd.read_excel(workbook, sheet_name="PCL")
    if (
        df.shape != (2554, 5)
        or not df.iloc[:, 3].eq(5).all()
        or not df.Library.eq("Prestwick Chemical Library").all()
    ):
        raise ValueError("Level or library")
    a = entries()
    for person, col in [(1, "donor1"), ("2a", "donor2a")]:
        b = df.loc[a[col + "_row"] - 2]
        if list(b.Name) != list(a.entry) or not b.Donor.eq(person).all():
            raise ValueError("Donor mismatch")
        np.testing.assert_allclose(b["Mean Z Score"], a[col], rtol=0, atol=1.0e-12)


def labels(check=False):
    t = entries()
    x = pd.DataFrame(
        {
            "location": [f"P{k:04}" for k in range(1, len(t) + 1)],
            "name": t.entry,
            "alias": "",
        }
    )
    emit("library.csv", x, check)
    return x


def collect(folder):
    import fetch
    import requests

    class Airway(requests.Session):
        def send(self, request, **kwargs):
            request.headers["User-Agent"] = (
                "DiffLab public airway research (https://github.com/difflabai/copd-perturb-gan)"
            )
            return super().send(request, **kwargs)

    with (
        patch.multiple(fetch, read=read, emit=emit),
        patch.object(fetch.requests, "Session", Airway),
    ):
        fetch.collect(folder)


def dictionary(db=None, check=False):
    import resolve
    from rdkit import RDLogger

    RDLogger.DisableLog("rdApp.*")
    t = labels(check)
    if db:
        s = resolve.subset(t, db)
        emit("dictionary.csv.gz", s, check)
    s = read("dictionary.csv.gz")
    a = resolve.resolve(t, s)
    emit("mapping.csv", a, check)
    print(a.status.value_counts().to_dict())


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--workbook", type=Path)
    p.add_argument("--fetch", type=Path)
    p.add_argument("--db", type=Path)
    p.add_argument("--labels", action="store_true")
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    if a.workbook:
        verify(a.workbook)
    if a.fetch and a.check:
        p.error("Check the published lookup offline")
    if a.labels or a.fetch:
        labels(a.check)
    if a.fetch:
        collect(a.fetch)
    if a.db or not (a.fetch or a.labels):
        dictionary(a.db, a.check)

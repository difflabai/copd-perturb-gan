"""Nearest secondary growth screen for each eligible chemical identity."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

# isort: off
from levels import HERE, registry, save
import dose

ANCHORS = tuple(sorted(10.0 / 4**i for i in range(8)))


def extract(root, write):
    q = registry()[["key", "inchikey"]].drop_duplicates()
    if not q.key.is_unique or not q.inchikey.is_unique:
        raise ValueError("Nonunique coverage")
    dose.verify(root, False)
    old = dose.PRISM
    try:
        dose.PRISM = ANCHORS
        links, rows = dose.prism(root, q)
    finally:
        dose.PRISM = old
    v = pd.DataFrame(rows)
    v = v.loc[v.screen.eq("PRISM secondary")].reset_index(drop=True)
    if v.duplicated(["key", "anchor"]).any() or not v.identity.eq("full").all():
        raise ValueError("PRISM coverage")
    control = pd.read_csv(HERE.parent / "hsp90/window_growth.csv")
    k = control.merge(v, on=["key", "anchor"], validate="1:1")
    if len(k) != len(control):
        raise ValueError("Missing prior matches")
    for col in ("panel", "A549"):
        np.testing.assert_allclose(
            k[col + "_x"], k[col + "_y"], rtol=1e-11, atol=1e-12, equal_nan=True
        )
    save(HERE / "growth_links.csv.gz", links, write)
    save(HERE / "growth.csv.gz", v, write)
    print(len(v), v.key.nunique(), "prior checked", len(k), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    extract(a.root, a.write)

"""Project only the required public hallway-test fields at each analysis stage."""

import argparse
import hashlib
import sys

import pandas as pd
from common import DESIGN, PREVIOUS, write

sys.path.insert(0, str(PREVIOUS))
from prepare import fetch


def main(mode):
    subject = "Subject"
    group = "Group (1= patients with COPD; 2 = healthy elderly)"
    distance = "Overground " + ("1" if mode == "inputs" else "2") + " 6MWD (m)"
    d = pd.read_excel(
        fetch(DESIGN["retest_source"]),
        sheet_name="Database_PLOS",
        usecols=[subject, group, distance],
    )
    d = d[d[group] == 1].copy()
    if len(d) != 61 or d[subject].isna().any() or d[subject].duplicated().any():
        raise ValueError("Unexpected COPD retest population")
    d["key"] = d[subject].map(
        lambda i: hashlib.sha256(f"hallway-retest/{i}".encode()).hexdigest()[:20]
    )
    label = "earlier" if mode == "inputs" else "later"
    d[label] = pd.to_numeric(d[distance])
    d["arm"] = "pre-rehabilitation retest"
    fields = ["key", label] + (["arm"] if mode == "inputs" else [])
    write(d.sort_values("key")[fields], f"retest_{mode}.csv")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=["inputs", "outcomes"])
    main(cli.parse_args().mode)

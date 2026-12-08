"""Group the published PEARL table 4 counts by the authors' risk bands."""

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from clinical_events.evaluate import read, table


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    write = cli.parse_args().write
    rows = read(HERE / "pearl.csv")
    if [int(r["score"]) for r in rows] != list(range(10)):
        raise ValueError("Expected PEARL scores zero through nine")
    bands = {"low": rows[:2], "intermediate": rows[2:5], "high": rows[5:]}
    cells, development = [], []
    for cohort, prefix, totals in (
        ("development", "derivation", (309, 824)),
        ("evaluation", "validation", (627, 1593)),
    ):
        for label, band in bands.items():
            pairs = [(int(r[prefix + "_events"]), int(r[prefix + "_n"])) for r in band]
            if any(not 0 <= e <= n or n == 0 for e, n in pairs):
                raise ValueError("Invalid published counts")
            e, n = map(sum, zip(*pairs))
            cells.append([cohort, label, label, label, e, n])
            if cohort == "development":
                development.append([label, e, n])
        if tuple(map(sum, zip(*(r[-2:] for r in cells if r[0] == cohort)))) != totals:
            raise ValueError("Published cohort totals differ")
    table(HERE / "development.csv", ["profile", "events", "n"], development, write)
    table(
        HERE / "cells.csv",
        ["cohort", "profile", "simple", "alternative", "events", "n"],
        cells,
        write,
    )


if __name__ == "__main__":
    main()

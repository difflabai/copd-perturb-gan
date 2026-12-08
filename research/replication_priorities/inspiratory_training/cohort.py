"""Reconstruct the randomized functional outcome cells from the published workbook."""

import argparse
import hashlib
import io
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean
from urllib.request import urlopen

from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from clinical_events.evaluate import table

URL = "https://journals.plos.org/plosone/article/file?type=supplementary&id=10.1371/journal.pone.0257595.s003"
SHA256 = "6cfa2485cb6c7a27899a359a3c6c84178beac71c8adc77687cb7ca797493c615"


def participants(book):
    arm = None
    for row in book["Feuil1"].values:
        name = str(row[0])
        if name.startswith("Experimental group"):
            arm = "active"
        elif name.startswith("Control group"):
            arm = "control"
        elif name == "SUBJECTS":
            header = row
        elif name.startswith("S") and name[1:].isdigit():
            yield name, arm, dict(zip(header, row, strict=True))


def records(book):
    for name, arm, values in participants(book):
        distance = values["6MWT post"] - values["6MWT pre"]
        pressure = values["PImax post"] - values["PImax pre"]
        yield (
            name,
            arm,
            int(values["PImax pre"] < 60),
            int(distance >= 30),
            {
                "six minute walk change m": distance,
                "inspiratory pressure change cmH2O": pressure,
            },
        )


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--source", type=Path, help="Local copy of the original workbook")
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    if args.source:
        raw = args.source.read_bytes()
    else:
        with urlopen(URL, timeout=45) as stream:
            raw = stream.read()
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("Source workbook digest differs")
    with io.BytesIO(raw) as source:
        book = load_workbook(source, read_only=True, data_only=True)
        observations = list(records(book))
        book.close()
    if len({row[0] for row in observations}) != len(observations):
        raise ValueError("Duplicate participant")
    groups = defaultdict(list)
    for identifier, arm, priority, response, changes in observations:
        digest = hashlib.sha256(("rehab-capacity-v1|" + identifier).encode()).digest()
        groups[arm, priority].append((digest, response, changes))
    cells = []
    measures = []
    for (arm, priority), members in sorted(groups.items()):
        ordered = sorted(members, key=lambda r: r[0])
        for fold in (0, 1):
            sample = ordered[fold::2]
            cells.append(
                [
                    fold,
                    arm,
                    priority,
                    len(sample),
                    sum(r[1] is not None for r in sample),
                    sum(r[1] == 1 for r in sample),
                ]
            )
        for outcome in members[0][2]:
            values = [r[2][outcome] for r in members if r[2][outcome] is not None]
            measures.append(
                [
                    arm,
                    priority,
                    outcome,
                    len(values),
                    f"{mean(values):.8f}" if values else "",
                ]
            )
    table(
        HERE / "cells.csv",
        ["fold", "arm", "priority", "n", "assessed", "events"],
        cells,
        args.write,
    )
    table(
        HERE / "secondary.csv",
        ["arm", "priority", "measure", "assessed", "mean_change"],
        measures,
        args.write,
    )
    for fold in (0, 1):
        folder = HERE / f"fold{fold}"
        if args.write:
            folder.mkdir(exist_ok=True)
        train = [
            [f"{arm}_{priority}", n, e]
            for f, arm, priority, n, observed, e in cells
            if f == fold
        ]
        table(folder / "development.csv", ["profile", "n", "events"], train, args.write)


if __name__ == "__main__":
    main()

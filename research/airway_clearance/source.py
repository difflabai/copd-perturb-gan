"""Reconstruct paired LCQ and CAT changes from the original plotted PDF paths."""

import argparse
import csv
import hashlib
import io
import urllib.request
from pathlib import Path

import numpy as np
import pikepdf

ROOT = Path(__file__).resolve().parent
URL = "https://spiral.imperial.ac.uk/server/api/core/bitstreams/bc91937b-2195-4243-8cfa-9d2f9dac2e06/content"
DIGEST = "1e0dd003e56e21ae7523c096a1a858aea7fcaa00055334cae4b7973a3418abd7"


def pairs(path):
    with pikepdf.open(path) as doc:
        instructions = pikepdf.parse_content_stream(doc.pages[113])
    selected = False
    circles = []
    ticks = set()
    for i, instruction in enumerate(instructions):
        op = str(instruction.operator)
        args = instruction.operands
        if op == "cm":
            selected = tuple(map(float, args)) == (
                0.337267,
                0,
                0,
                0.333551,
                346.941,
                179.087,
            )
        if selected and op == "m":
            ticks.add(tuple(map(float, args)))
        if selected and op == "s":
            marker = instructions[i - 5 : i]
            assert [str(v.operator) for v in marker] == ["m", "c", "c", "c", "c"]
            x = float(marker[1].operands[-2])
            y = float(marker[0].operands[1])
            circles.append((x, y))
    # Tick positions in the panel-local coordinates. The page and the labels
    # identify the endpoints as -15 to +15 LCQ points and -60 to +40 CAT.
    assert {(90.84, 85.11), (551.16, 85.11), (90.84, 391.95)} <= ticks
    out = []
    for x, y in circles:
        lcq = -15 + 30 * (x - 90.84) / (551.16 - 90.84)
        cat = -60 + 100 * (y - 85.11) / (391.95 - 85.11)
        assert abs(cat - round(cat)) < 0.05
        out.append((round(lcq, 4), round(cat)))
    return out


def extract(path):
    if not path.exists():
        with urllib.request.urlopen(URL, timeout=45) as response:
            path.write_bytes(response.read())
    assert hashlib.sha256(path.read_bytes()).hexdigest() == DIGEST
    observations = pairs(path)
    folds = np.empty(len(observations), dtype=int)
    folds[np.random.default_rng(42017).permutation(len(folds))] = (
        np.arange(len(folds)) % 4
    )
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["marker", "fold", "lcq_change", "cat_change"])
    for i, (lcq, cat) in enumerate(observations):
        w.writerow([i + 1, int(folds[i]), lcq, cat])
    return out.getvalue()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    data = extract(args.pdf)
    target = ROOT / "changes.csv"
    if args.write:
        target.write_text(data)
    else:
        assert data == target.read_text()

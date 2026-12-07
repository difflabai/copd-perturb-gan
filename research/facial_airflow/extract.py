"""Extract responses from the COPD panels on page 66 of the accepted manuscript."""

import argparse
import hashlib
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

from data import ROOT, record

PDF_HASH = "f52ec7bcb8dbdc097b9b147d0b932805126e76d3d1a9ab29766dde14c339e302"
IMAGE_HASH = "0eaf256b21aa03c487256618a1f4221d6f5df82161c4fcb857ce8d8045cad9ea"

# IDs and printed percentage labels read left to right in panels B and C.
# E and F sort the symptom changes independently, hence the second ID sequence.
PANELS = {
    "face": {
        "endurance_ids": [16, 31, 10, 4, 5, 23, 24, 27, 20, 17, 2, 32],
        "endurance_pct": [252, 303, 106, 222, 64, 47, 63, 62, 33, 16, 14, 0.2],
        "endurance_x": [
            929,
            968,
            1007,
            1046,
            1085,
            1124,
            1163,
            1202,
            1241,
            1280,
            1319,
            1358,
        ],
        "symptom_ids": [32, 31, 4, 2, 5, 10, 17, 20, 24, 16, 27, 23],
        "symptom_x": [
            929,
            968,
            1007,
            1046,
            1085,
            1124,
            1163,
            1202,
            1241,
            1280,
            1319,
            1358,
        ],
        "endurance_line": (376, 380),
        "symptom_line": (672, 675),
    },
    "no_fan": {
        "endurance_ids": [26, 18, 9, 1, 30, 33, 22],
        "endurance_pct": [460, 165, 144, 23, 42, 33, 53],
        "endurance_x": [1600, 1644, 1688, 1731, 1775, 1819, 1862],
        "symptom_ids": [26, 18, 22, 9, 33, 1, 30],
        "symptom_x": [1597, 1641, 1685, 1729, 1772, 1816, 1860],
        "endurance_line": (379, 383),
        "symptom_line": (671, 674),
    },
}


def extract(rgb, arm, panel, write):
    ids = panel["endurance_ids"]
    if set(ids) != set(panel["symptom_ids"]) or len(ids) != len(set(ids)):
        raise ValueError("Outcome panels contain different participants")
    relief = {}
    black = rgb.max(axis=2) < 90
    # Borg lines are superimposed on the bars. Check on both sides of each
    # threshold line, then distinguish an exact one-unit fall from a short bar.
    top, bottom = panel["symptom_line"]
    for pid, x in zip(panel["symptom_ids"], panel["symptom_x"], strict=True):
        column = black[:, x - 10 : x + 11].mean(axis=1) > 0.65
        before_line = column[top - 2]
        beyond_line = column[bottom + 2]
        if before_line != column[top - 6] or (beyond_line and not before_line):
            raise ValueError(f"Unresolved Borg bar at ID {pid}")
        relief[pid] = bool(before_line)
    top, bottom = panel["endurance_line"]
    rows = []
    for pid, pct, x in zip(
        ids, panel["endurance_pct"], panel["endurance_x"], strict=True
    ):
        column = black[:, x - 10 : x + 11].mean(axis=1) > 0.65
        # A bar immediately below the dashed line may touch it behind the ink.
        # Retain these cases explicitly for sensitivity to threshold resolution.
        reaches = bool(column[top - 1])
        touches = bool(column[bottom + 1])
        rows.append(
            {
                "figure_id": pid,
                "endurance_gain_percent": pct,
                "absolute_line": "above"
                if reaches
                else ("touching" if touches else "below"),
                "borg_relief": relief[pid],
            }
        )
    record(
        ROOT / "sources" / f"{arm}.json",
        sorted(rows, key=lambda r: r["figure_id"]),
        write,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manuscript", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if hashlib.sha256(args.manuscript.read_bytes()).hexdigest() != PDF_HASH:
        raise ValueError("Manuscript differs from the audited edition")
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(
            [
                "pdfimages",
                "-f",
                "66",
                "-l",
                "66",
                "-j",
                str(args.manuscript),
                f"{tmp}/figure",
            ],
            check=True,
        )
        image = Path(tmp) / "figure-000.jpg"
        if hashlib.sha256(image.read_bytes()).hexdigest() != IMAGE_HASH:
            raise ValueError("Unexpected figure encoding")
        rgb = np.asarray(Image.open(image).convert("RGB"))
    for arm, panel in PANELS.items():
        extract(rgb, arm, panel, args.write)

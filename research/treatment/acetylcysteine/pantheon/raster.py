"""Independent check of line and tick positions in a Poppler rendering of Figure 3."""

import argparse
import csv
import hashlib
import io
import statistics
import subprocess
from pathlib import Path

from pantheon import FOLDER, PDF, TICKS, require, store
from PIL import Image


def axis(pix, x, y, vertical):
    run = [
        k
        for k in range(-16, 17)
        if max(pix[x if vertical else x + k, y + k if vertical else y]) < 125
    ]
    require(2 <= len(run) <= 7, "Missing tick mark")
    return (y if vertical else x) + statistics.mean(run)


def raster(pdf):
    require(hashlib.sha256(pdf.read_bytes()).hexdigest() == PDF, "Unexpected PDF")
    args = [
        "pdftoppm",
        "-f",
        "5",
        "-l",
        "5",
        "-r",
        "720",
        "-singlefile",
        "-x",
        "3100",
        "-y",
        "1400",
        "-W",
        "2550",
        "-H",
        "5400",
        "-png",
        str(pdf.resolve()),
    ]
    raw = subprocess.run(args, capture_output=True, check=True).stdout
    frame = Image.open(io.BytesIO(raw)).convert("RGB")
    require(frame.size == (2550, 5400), "Bad chart crop")
    pix = frame.load()
    rows = []
    for event, bottom in enumerate([1420, 3356, 5281], 1):
        hi = axis(pix, 60, bottom - 1315, True)
        lo = axis(pix, 60, bottom, True)
        for day, x0 in zip(TICKS[1:], [269, 650, 1225, 1800, 2376], strict=True):
            x = axis(pix, x0, bottom + 18, False)
            for arm in ["NAC", "placebo"]:
                points = []
                for i in range(round(x) - 1, round(x) + 2):
                    for j in range(round(hi) - 4, round(lo)):
                        r, g, b = pix[i, j]
                        if (
                            (b - r > 65 and b - g > 50)
                            if arm == "NAC"
                            else (r - b > 65 and r - g > 65)
                        ):
                            # A legend is above the plotted lines at the sampled times.
                            points.append(j)
                r = (statistics.median(points) - hi) / (lo - hi) if points else None
                rows.append(
                    {
                        "arm": arm,
                        "day": day,
                        "event": event,
                        "pixels": len(points),
                        "raster": r,
                    }
                )
    return rows


def run(pdf, write):
    vals = raster(pdf)
    with (FOLDER / "milestones.csv").open() as f:
        original = {
            (r["arm"], int(r["day"]), int(r["event"])): r for r in csv.DictReader(f)
        }
    for z in vals:
        q = original[z["arm"], z["day"], z["event"]]
        z["vector"] = float(q["risk"])
        z["absolute_error"] = (
            None if z["raster"] is None else abs(z["raster"] - z["vector"])
        )
        z["within"] = (
            None
            if z["raster"] is None
            else float(q["low"]) <= z["raster"] <= float(q["high"])
        )
    usable = [r for r in vals if r["raster"] is not None]
    print(
        "Recovered",
        len(usable),
        "of",
        len(vals),
        "inside reading range",
        sum(x["within"] for x in usable),
        "largest absolute difference",
        max(x["absolute_error"] for x in usable),
    )
    print([x for x in vals if not x["within"]])
    for x in vals:
        if x["day"] == 360:
            print(x)
    store("raster", vals, write)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("pdf", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    run(args.pdf, args.write)

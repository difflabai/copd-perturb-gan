"""Digitize visible observation circles from RAPID Figure S1, excluding fitted lines."""

import argparse
import csv
import hashlib
import io
import tempfile
from pathlib import Path
from urllib.request import urlopen

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, find_objects, label

ROOT = Path(__file__).resolve().parent
FIG = "https://pmc-oa-opendata.s3.amazonaws.com/PMC5651313.1/BCP-83-2386-s002.tif"
IDS = [
    [9113, 9116, 9117, 9118],
    [3604, 4202, 4305, 6501],
    [14301, 15106, 15109, 2301],
    [10106, 10204, 10207, 12102],
]
CONTROL = {9117, 3604, 15106, 15109, 12102}
TOP = [[62, 40, 54, 42], [54, 54, 48, 50], [42, 38, 28, 42], [46, 12, 60, 62]]
Y_BOUNDS = [(95, 349), (394, 647), (692, 948), (993, 1250)]
X_BOUNDS = [(139, 455), (537, 853), (938, 1254), (1337, 1654)]


def centers(mask):
    ix = np.flatnonzero(mask)
    return [
        float(g.mean())
        for g in np.split(ix, np.nonzero(np.diff(ix) > 1)[0] + 1)
        if len(g)
    ]


def calibration(axis, units):
    model = np.polyfit(axis, units, 1)
    if max(abs(np.polyval(model, axis) - units)) > max(np.diff(sorted(units))) * 0.05:
        raise ValueError("Irregular axis ticks")
    return model


def extract(path, early):
    if (
        hashlib.sha256(path.read_bytes()).hexdigest()
        != "0237a1bd79fd40c1a0e55850ab9be4779f1038f9cf430b00ed842a034b776793"
    ):
        raise ValueError("Different figure release")
    array = np.array(Image.open(path).convert("RGB"))
    dark = array.max(axis=2) < 120
    ticks = centers(dark[37:50].sum(axis=0) > 10)
    assert len(ticks) == 16
    observations = []
    for row, (y0, y1) in enumerate(Y_BOUNDS):
        for col, (x0, x1) in enumerate(X_BOUNDS):
            pid = IDS[row][col]
            dx = calibration(ticks[4 * col : 4 * col + 4], np.arange(4) * 500)
            ytick = centers(dark[y0:y1, x0 - 13 : x0 - 6].sum(axis=1) > 5)
            if len(ytick) < 5:
                raise ValueError("Incomplete y axis")
            dy = calibration(
                np.array(ytick) + y0, TOP[row][col] - 2 * np.arange(len(ytick))
            )
            edge = int((800 - dx[1]) / dx[0])
            lo, hi = (x0 + 1, edge) if early else (edge, x1)
            colored = array[y0:y1, lo:hi]
            mask = (
                (colored[:, :, 0] < 130)
                & (colored[:, :, 1] > 150)
                & (colored[:, :, 2] > 200)
            )
            distance = distance_transform_edt(np.pad(mask, 1))[1:-1, 1:-1]
            # The published solid lines have radius ~2 pixels and the dots ~9.
            components, _ = label(distance >= 5.3)
            for j, box in enumerate(find_objects(components), 1):
                y, x = np.nonzero(components[box] == j)
                if len(x) < 6:
                    raise ValueError(f"Uncertain marker: {pid}, {j}")
                cx, cy = x.mean() + box[1].start + lo, y.mean() + box[0].start + y0
                day, density = np.polyval(dx, cx), np.polyval(dy, cy)
                if early != (day <= 750):
                    raise ValueError("Unexpected visit near extraction boundary")
                observations.append(
                    (
                        pid,
                        "placebo" if pid in CONTROL else "active",
                        round(cx, 2),
                        round(cy, 2),
                        round(day, 2),
                        round(density, 3),
                    )
                )
    buf = io.StringIO(newline="")
    wr = csv.writer(buf, lineterminator="\n")
    wr.writerow(["panel_id", "initial_arm", "pixel_x", "pixel_y", "day", "density"])
    wr.writerows(sorted(observations, key=lambda row: (row[0], row[4])))
    return buf.getvalue()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase", choices=["initial", "extension"])
    p.add_argument("--figure", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        file = a.figure or Path(tmp) / "figure.tif"
        if not a.figure:
            with urlopen(FIG, timeout=30) as r:
                file.write_bytes(r.read())
        data = extract(file, a.phase == "initial")
    out = ROOT / (a.phase + ".csv")
    if a.write:
        out.write_text(data)
    elif out.read_text() != data:
        raise ValueError("Changed plotted observations")
    print(a.phase, len(data.splitlines()) - 1, "markers")

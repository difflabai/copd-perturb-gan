"""Recover the open-label walking marks and six-month ranked trial changes."""

import argparse
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from scipy.ndimage import find_objects, label

from external import FILES
from source import NUM, checked, table


def crossover(pdf):
    with tempfile.TemporaryDirectory() as temp:
        svg = Path(temp) / "page.svg"
        subprocess.run(
            ["pdftocairo", "-svg", "-f", "9", "-l", "9", str(pdf), str(svg)], check=True
        )
        paths = ET.parse(svg).findall(".//{*}path")
    ts = []
    pts = []
    for p in paths:
        if not p.get("d") or not p.get("stroke"):
            continue
        v = np.array(list(map(float, re.findall(NUM, p.get("d"))))).reshape(-1, 2)
        if p.get("transform"):
            t = list(map(float, re.findall(NUM, p.get("transform"))))
            v = v @ np.array([[t[0], t[1]], [t[2], t[3]]]) + t[4:]
        lo, hi = v.min(0), v.max(0)
        x, y = (lo + hi) / 2
        if (
            len(v) == 2
            and 117 < lo[0] < 117.3
            and 119.45 < hi[0] < 119.6
            and 120 < y < 250
            and abs(hi[1] - lo[1]) < 0.05
        ):
            ts.append(y)
        if (
            p.get("fill") == "rgb(100%, 0%, 0%)"
            and 130 < x < 160
            and 120 < y < 250
            and np.all(hi - lo < 3)
        ):
            pts.append(y)
    assert len(ts) == 6 and len(pts) == 12
    return np.sort((max(ts) - np.array(pts)) * 500 / np.ptp(ts) - 300)


def waterfall(pdf, dpi):
    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp) / "w"
        subprocess.run(
            [
                "pdftoppm",
                "-f",
                "48",
                "-l",
                "48",
                "-r",
                str(dpi),
                "-singlefile",
                "-png",
                str(pdf),
                str(dest),
            ],
            check=True,
        )
        page = np.asarray(Image.open(dest.with_suffix(".png")).convert("RGB"))
    ratio = dpi / 300
    rows = []
    # End grid lines mark +250 and -200 metres. The table denominators give the
    # count of equally spaced bars in each panel. Their x positions are ranks.
    for arm, n, x0, dx, yt, yb in [
        ("valve", 63, 455, 12.61, 1248, 1685),
        ("control", 31, 1434.5, 25.73, 1246.5, 1685),
    ]:
        top, bottom = yt * ratio, yb * ratio
        origin = top + (bottom - top) * 250 / 450
        for i in range(n):
            x = round((x0 + i * dx) * ratio)
            half = round(2 * ratio)
            strip = page[int(top) : int(bottom) + 1, x - half : x + half + 1].astype(
                int
            )
            blue = (
                (strip[:, :, 2] - strip[:, :, 0] > 32)
                & (strip[:, :, 2] > 105)
                & (strip[:, :, 0] < 210)
            ).sum(axis=1) >= 1
            dark = (strip.max(axis=2) < 98).sum(axis=1) >= 2
            runs = []
            for (s,) in find_objects(label(blue | dark)[0]):
                lo, hi = s.start + int(top), s.stop - 1 + int(top)
                if hi - lo >= 2 * ratio or (
                    abs((lo + hi) / 2 - origin) < 4 * ratio and hi - lo >= ratio
                ):
                    runs.append((lo, hi))
            value = 0.0
            if runs:
                lo = min(v[0] for v in runs)
                hi = max(v[1] for v in runs)
                end = lo - 0.5 if origin - lo > hi - origin else hi + 0.5
                value = (origin - end) * 450 / (bottom - top)
            rows.append(
                (
                    arm,
                    i + 1,
                    value,
                    not runs,
                    bool(runs and runs[-1][1] >= bottom - 2 * ratio and value < 0),
                )
            )
    return pd.DataFrame(
        rows, columns=["arm", "rank", "walk_m", "unresolved_near_zero", "at_lower_axis"]
    )


def recover(folder, write):
    for name in ["cross_sup.pdf", "transform.pdf"]:
        checked(folder / name, *FILES[name])
    values = crossover(folder / "cross_sup.pdf")
    table(
        pd.DataFrame({"graph_rank": np.arange(1, len(values) + 1), "walk_m": values}),
        "crossover_walk.csv",
        write,
    )
    first = waterfall(folder / "transform.pdf", 300)
    other = waterfall(folder / "transform.pdf", 420)
    first["render_420_m"] = other.walk_m
    first["absolute_render_difference"] = abs(first.walk_m - other.walk_m)
    assert (
        len(first) == 94 and (first.groupby("arm").walk_m.diff().dropna() >= -2).all()
    )
    table(first, "transform_walk.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    recover(a.folder, a.write)

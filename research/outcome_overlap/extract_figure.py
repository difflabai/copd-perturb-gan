"""Recover both CAT panels from the publisher's original PDF and JPEG."""

import argparse
import hashlib
import re
import subprocess
import tempfile
from pathlib import Path
from xml.etree import ElementTree

import numpy as np
import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parent


def verify(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected publisher file: {path.name}")


def vector(path):
    verify(path, "a23702a00b0e7b8094800badef8d8afcf88f89c7193107892e772d4aeeeeb100")
    with tempfile.TemporaryDirectory() as tmp:
        svg = Path(tmp) / "supp.svg"
        subprocess.run(
            ["pdftocairo", "-f", "7", "-l", "7", "-svg", str(path), str(svg)],
            check=True,
        )
        page = ElementTree.parse(svg).getroot()
    # In panel A the 100 and 0 ticks are at page y=134.0994 and 206.0994.
    # Subtract the panel origin; the PDF y direction is inverted in path matrices.
    rows, filled = [], set()
    for p in page.iter("{http://www.w3.org/2000/svg}path"):
        d = p.get("d", "")
        coords = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", d)]
        matrix = [
            float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", p.get("transform", ""))
        ]
        pink = "62.699" in p.get("fill", "")
        if d.count("L") == 3 and coords and 190 < coords[0] < 228:
            x = (max(coords[::2]) + min(coords[::2])) / 2
            y = (max(coords[1::2]) + min(coords[1::2])) / 2
            if not matrix and pink:
                filled.add((round(x, 1), round(y, 1)))
            if matrix == [1, 0, 0, -1, 0, 792]:
                y = 792 - y
                rows.append(("quercetin", x, y, None))
        elif len(matrix) == 6 and 145 < matrix[4] < 172 and d.count("C") == 4:
            rows.append(("placebo", matrix[4] - 3.6, matrix[5], pink))
    return [
        (
            arm,
            (round(x, 1), round(y, 1)) in filled if pink is None else pink,
            (206.0994 - y) / 0.72,
        )
        for arm, x, y, pink in rows
    ]


def raster(path):
    verify(path, "8b95eacc8ed3e608be016e45890dd30da7f2f0fa2c1db3b9bf6296859b1618f1")
    pixels = np.asarray(Image.open(path).convert("L"))

    def tick(low, high):
        return low + np.flatnonzero(pixels[low:high, 300] < 160).mean()

    top, zero, bottom = tick(238, 260), tick(676, 694), tick(1110, 1133)
    rows = []
    for i in range(13):
        x = round((135 + i * 33.65) * pixels.shape[1] / 570)
        edges = 260 + np.flatnonzero(pixels[260:1110, x] < 150)
        end = edges[np.abs(edges - zero) > 6]
        if len(end) and np.ptp(end) > 7:
            raise ValueError("Expected one narrow bar edge in panel A")
        pct = (zero - end.mean()) * 200 / (bottom - top) if len(end) else 0.0
        rows.append(("placebo" if i < 4 else "quercetin", i in (3, 6, 7, 8, 9), pct))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("supplement_pdf", type=Path)
    parser.add_argument("figure_jpeg", type=Path)
    args = parser.parse_args()
    rows = []
    for left, right in zip(
        sorted(vector(args.supplement_pdf)),
        sorted(raster(args.figure_jpeg)),
        strict=True,
    ):
        arm, smoker, value = left
        if left[:2] != right[:2] or abs(value - right[2]) > 2:
            raise ValueError("Published CAT panels disagree on group or percent change")
        rows.append(
            {
                "arm": arm,
                "smoking": "current" if smoker else "former",
                "supplement_pct": value,
                "main_pct": right[2],
            }
        )
    if len(rows) != 13:
        raise ValueError("Expected all 13 plotted participants")
    pd.DataFrame(rows).to_csv(ROOT / "figure.csv", index=False, float_format="%.4f")


if __name__ == "__main__":
    main()

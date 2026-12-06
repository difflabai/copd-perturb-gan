"""Extract horizontal survival steps from Murphy et al., Figure 2, using Poppler."""

import argparse
import csv
import hashlib
import re
import subprocess
import tempfile
from pathlib import Path
from xml.etree import ElementTree

PAPER_SHA256 = "8362de83ecde04d02d42170a2556483a6878d2c71d4753de7e78a08736ef4be0"
NUMBER = r"[-+]?(?:\d*\.\d+|\d+)(?:[Ee][-+]?\d+)?"


def extract(pdf):
    if hashlib.sha256(pdf.read_bytes()).hexdigest() != PAPER_SHA256:
        raise ValueError("Expected the UCL repository copy of the trial report")
    with tempfile.TemporaryDirectory() as tmp:
        svg = Path(tmp) / "figure.svg"
        subprocess.run(
            ["pdftocairo", "-f", "7", "-l", "7", "-svg", str(pdf), str(svg)], check=True
        )
        paths = ElementTree.parse(svg).getroot().findall(".//{*}path")
    # Coordinates in page points at the 0/12 month ticks and the 0%/100% grid lines.
    x0, x12 = 191.297, 396.441
    y0, y100 = 223.652, 101.145
    segments = {"NIV": [], "control": []}
    for path in paths:
        style = dict(
            pair.split(":", 1)
            for pair in path.get("style", "").split(";")
            if ":" in pair
        )
        attrs = {**style, **path.attrib}
        stroke = attrs.get("stroke", "")
        rgb = [float(s) for s in re.findall(NUMBER, stroke)]
        if len(rgb) != 3 or abs(float(attrs.get("stroke-width", "0")) - 0.8) > 0.002:
            continue
        if max(abs(v - w) for v, w in zip(rgb, (19.86, 30.64, 34.98))) < 0.1:
            arm = "NIV"
        elif max(abs(v - w) for v, w in zip(rgb, (96.47, 52.94, 7.06))) < 0.1:
            arm = "control"
        else:
            continue
        transform = [float(v) for v in re.findall(NUMBER, path.get("transform", ""))]
        coords = [float(v) for v in re.findall(NUMBER, path.get("d", ""))]
        if transform[:4] != [1, 0, 0, -1] or len(coords) != 4:
            raise ValueError("Unexpected survival path geometry")
        x1, b1, x2, b2 = coords
        if x1 == x2:
            continue
        if abs(b2 - b1) > 0.005 or x2 < x1:
            raise ValueError("Expected a horizontal step")
        left = max(0.0, (x1 + transform[4] - x0) * 12 / (x12 - x0))
        right = min(12.0, (x2 + transform[4] - x0) * 12 / (x12 - x0))
        survival = min(1.0, max(0.0, (y0 - (transform[5] - b1)) / (y0 - y100)))
        if right > left:
            segments[arm].append((left, right, survival))
    rows = []
    for arm, steps in segments.items():
        steps.sort()
        if not steps or steps[0][0] > 0.01 or abs(steps[-1][1] - 12) > 0.02:
            raise ValueError("Survival steps did not span the full year")
        for i, (left, right, survival) in enumerate(steps):
            if i and (
                abs(left - steps[i - 1][1]) > 0.005
                or survival > steps[i - 1][2] + 0.001
            ):
                raise ValueError("Discontinuous or increasing survival path")
            rows.append(
                dict(
                    arm=arm,
                    start_month=round(left, 4) if i else 0.0,
                    end_month=round(steps[i + 1][0], 4) if i + 1 < len(steps) else 12.0,
                    admission_free_probability=round(survival, 4),
                )
            )
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = extract(args.pdf)
    with args.output.open("w") as f:
        w = csv.DictWriter(f, fieldnames=result[0], lineterminator="\n")
        w.writeheader()
        w.writerows(result)

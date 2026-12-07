"""Check plotted changes independently with Poppler's SVG rendering backend."""

import argparse
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

import numpy as np

ROOT = Path(__file__).resolve().parent
NUMBER = r"-?\d+(?:\.\d+)?"
LINE = re.compile(rf"M ({NUMBER}) ({NUMBER}) L ({NUMBER}) ({NUMBER})")


def verify(pdf):
    with TemporaryDirectory() as d:
        out = Path(d) / "page.svg"
        subprocess.run(
            ["pdftocairo", "-f", "114", "-l", "114", "-svg", str(pdf), str(out)],
            check=True,
        )
        root = ET.parse(out).getroot()
    paths = list(root.iter("{http://www.w3.org/2000/svg}path"))
    circles = [
        p
        for p in paths
        if p.get("d", "").count(" C ") == 4 and p.get("stroke-width") == "0.36"
    ]
    transforms = {p.get("transform") for p in circles}

    # The last two local panels lie below the others in SVG page coordinates.
    def offsets(transform):
        return tuple(map(float, re.findall(NUMBER, transform)[-2:]))

    lower = sorted(transforms, key=lambda t: offsets(t)[1])[-2:]
    for transform in lower:
        cat = offsets(transform)[0] > 300
        ticks = [
            p
            for p in paths
            if p.get("transform") == transform and p.get("stroke-width") == "2.16"
        ]
        xs, ys = [], []
        for p in ticks:
            for x, y, x2, y2 in LINE.findall(p.get("d", "")):
                x, y, x2, y2 = map(float, (x, y, x2, y2))
                if abs(x - x2) < 0.01 and 10 < y - y2 < 15:
                    xs.append(x)
                if abs(y - y2) < 0.01 and 10 < x - x2 < 15:
                    ys.append(y)
        pts = []
        for p in circles:
            if p.get("transform") != transform:
                continue
            # The extreme control coordinates bound the symmetric circular marker.
            numbers = list(map(float, re.findall(NUMBER, p.get("d"))))
            x = (max(numbers[::2]) + min(numbers[::2])) / 2
            y = (max(numbers[1::2]) + min(numbers[1::2])) / 2
            pts.append(
                [
                    np.interp(x, [min(xs), max(xs)], [-15 if cat else -10, 15]),
                    np.interp(y, [min(ys), max(ys)], [-60, 40] if cat else [-100, 100]),
                ]
            )
        table = np.genfromtxt(
            ROOT / ("changes.csv" if cat else "vas.csv"), delimiter=",", names=True
        )
        pair = np.array(pts)
        np.testing.assert_allclose(pair[:, 0], table["lcq_change"], rtol=0, atol=0.002)
        np.testing.assert_allclose(
            pair[:, 1],
            table["cat_change" if cat else "vas_change"],
            rtol=0,
            atol=0.05 if cat else 0.012,
        )
        print("Verified", len(pts), "plotted CAT pairs" if cat else "plotted VAS pairs")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    verify(parser.parse_args().pdf)

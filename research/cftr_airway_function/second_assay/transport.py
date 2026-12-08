"""Recover five linked donor means from Tanjala et al. Figure 5B(ii)."""

import argparse
import hashlib
import itertools
import subprocess
import tempfile
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd
from panel import table
from PIL import Image
from scipy.ndimage import find_objects, label

URL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC11234710.1/PMC11234710.1.pdf"
DIGEST = "a675ba450d732a38b732bf724aab326539fd06f4d3da4002cba7c07dde6a1a1d"


def centers(mask):
    points = []
    for ys, xs in find_objects(label(mask)[0]):
        block = mask[ys, xs]
        if (
            100 <= block.sum() <= 150
            and 10 <= xs.stop - xs.start <= 15
            and 10 <= ys.stop - ys.start <= 15
        ):
            y, x = np.where(block)
            points.append((x.mean() + xs.start, y.mean() + ys.start))
    assert len(points) == 5
    return np.array(sorted(points, key=lambda pt: -pt[1]))


def links(a, first, second):
    gray = (a.min(2) + a.max(2)) / 2
    costs = np.zeros((5, 5))
    for i, (x1, y1) in enumerate(first):
        for j, (x2, y2) in enumerate(second):
            xs = np.arange(round(x1) + 9, round(x2) - 8)
            ys = np.rint(y1 + (y2 - y1) * (xs - x1) / (x2 - x1)).astype(int)
            costs[i, j] = np.min(
                [gray[ys + off, xs] for off in [-1, 0, 1]], axis=0
            ).mean()
    ranked = sorted(
        (costs[np.arange(5), perm].sum(), perm)
        for perm in itertools.permutations(range(5))
    )
    assert ranked[1][0] - ranked[0][0] > 30
    return ranked[0][1]


def recover(pdf, write):
    if not pdf.is_file():
        with urlopen(URL, timeout=30) as r:
            data = r.read()
        assert hashlib.sha256(data).hexdigest() == DIGEST
        pdf.write_bytes(data)
    assert hashlib.sha256(pdf.read_bytes()).hexdigest() == DIGEST
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(
            [
                "pdfimages",
                "-f",
                "7",
                "-l",
                "7",
                "-j",
                str(pdf),
                str(Path(tmp) / "figure"),
            ],
            check=True,
        )
        a = np.asarray(Image.open(Path(tmp) / "figure-000.jpg")).astype(int)
    assert a.shape == (796, 1418, 3)
    r, g, b = a.transpose(2, 0, 1)
    yy, xx = np.ogrid[: a.shape[0], : a.shape[1]]
    region = (xx > 1250) & (yy > 60) & (yy < 385)
    iv = centers(region & (b - r > 100) & (b - g > 70))
    sk = centers(region & (r - b > 100) & (r - g > 30) & (g - b > 50))
    paired = sk[list(links(a, iv, sk))]
    tick_slices = find_objects(label(a[:390, 1175].max(1) < 100)[0])
    ticks = np.array([(s[0].start + s[0].stop - 1) / 2 for s in tick_slices])
    assert len(ticks) == 6 and np.ptp(np.diff(ticks)) < 2

    def velocity(y):
        return (y - ticks[-1]) * (-10 / (ticks[-1] - ticks[0]))

    rows = pd.DataFrame(
        {
            "donor": [f"P{i}" for i in range(1, 6)],
            "vx_x": iv[:, 0],
            "vx_y": iv[:, 1],
            "sk_x": paired[:, 0],
            "sk_y": paired[:, 1],
            "ivacaftor": velocity(iv[:, 1]),
            "SK-POT1": velocity(paired[:, 1]),
        }
    )
    table(rows, "mucus_pairs.csv", write)
    for donor in rows.donor:
        tr = rows[rows.donor != donor][["donor", "ivacaftor", "SK-POT1"]]
        table(tr, f"mucus_train_{donor}.csv", write)
    table(rows[["donor", "ivacaftor"]], "mucus_first.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    recover(a.pdf, a.write)

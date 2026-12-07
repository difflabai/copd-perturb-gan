"""Recover the paired six-minute walks from figure 1 of the open COPD pilot."""

import argparse
import csv
import hashlib
import io
from pathlib import Path
from urllib.request import urlopen

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
URL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC5448530.1/10.1086_689291-fig1.jpg"
SHA = "4c9c00dc40cd69caeee87acee94ed2bf8d68671c9cccf3e77ab312cad84c926d"
# Approximate vertical pixels of linked endpoints from the published lines.
GUIDES = [
    (305, 131),
    (287, 328),
    (287, 107),
    (282, 502),
    (259, 43),
    (218, 189),
    (189, 189),
    (159, 73),
    (154, 117),
]


def recover(img, xleft, xright, top, bottom, guides):
    records = []
    for first, last in guides:
        xs = np.arange(
            round(xleft + (xright - xleft) * 0.06),
            round(xright - (xright - xleft) * 0.06),
        )
        xs = xs.astype(float)
        slope = (last - first) / (xright - xleft)
        intercept = first - slope * xleft
        for _ in range(4):
            estimate = intercept + slope * xs
            ys = np.rint(estimate).astype(int)[None, :] + np.arange(-3, 4)[:, None]
            dark = (255 - img[ys, xs.astype(int)]).astype(float)
            mass = dark.sum(axis=0)
            valid = mass > 80
            centers = (ys * dark).sum(axis=0) / np.maximum(mass, 1)
            valid &= abs(centers - estimate) < 2
            assert valid.mean() > 0.90
            slope, intercept = np.polyfit(xs[valid], centers[valid], 1)
        y = intercept + slope * np.array([xleft, xright])
        values = 325 + (top - y) * 250 / (bottom - top)
        records.append(np.rint(values).astype(int))
    assert len(np.unique(records, axis=0)) == 9
    return np.array(sorted(records, key=lambda pair: (pair[0], pair[1])))


def table(raw):
    assert hashlib.sha256(raw).hexdigest() == SHA
    img = np.asarray(Image.open(io.BytesIO(raw)).convert("L"))
    assert img.shape == (565, 684)
    pairs = recover(img, 248, 520, 24, 508, GUIDES)
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["id", "baseline", "week16", "fold"])
    for i, (a, b) in enumerate(pairs):
        w.writerow([i + 1, a, b, int((pairs[:, 0] < a).sum()) % 3])
    return out.getvalue()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--jpg", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    if args.jpg:
        raw = args.jpg.read_bytes()
    else:
        with urlopen(URL, timeout=30) as stream:
            raw = stream.read()
    data = table(raw)
    dest = ROOT / "pilot.csv"
    if args.write:
        dest.write_text(data)
    else:
        assert dest.read_text() == data
    print("Verified the nine participant walking pairs.")

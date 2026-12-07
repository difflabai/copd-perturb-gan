"""Recover the two published Danish ITT survival curves from their original figure pixels."""

import argparse
import hashlib
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen

import numpy as np
from PIL import Image

from data import ROOT, record

BASE = "https://pmc-oa-opendata.s3.amazonaws.com/PMC10512815.1/"
PANELS = {
    2: (
        "ahrf_or_death",
        92,
        363,
        "90408eb7946112717b3d7bc391a03e4e74c065f12231c6f142d36b85597c3776",
    ),
    3: (
        "death",
        91,
        363,
        "7313a6e58e96cdbdb1e6bded09d0aafb5220449e2197a36092b8bedd055683e8",
    ),
}
RISK_TABLES = {
    2: [[28, 23, 19, 19, 18, 18, 18, 16], [27, 16, 14, 13, 13, 11, 11, 10]],
    3: [[28, 27, 26, 24, 22, 22, 22, 20], [27, 25, 25, 25, 24, 24, 23, 21]],
}
X0, X350 = 110, 736


def read_arm(own, other, top, bottom, risk):
    n = risk[0]
    # Both curves coincide at the start. Elsewhere the upper paint layer
    # can also hide the lower one where the two lines occupy the same pixels.
    levels = []
    for x in range(X0, 759):
        ys = np.flatnonzero(own[:, x])
        if not len(ys):
            ys = np.flatnonzero(other[:, x])
        if not len(ys):
            raise ValueError(f"Missing line at pixel {x}")
        levels.append((np.median(ys) - top) * n / (bottom - top))
    levels = np.asarray(levels)
    # The plateau heights agree with the remaining integer risk sets. Abrupt
    # drops span intermediate values in a column. Locate their mid-height.
    # A one-column colour overlap at the edge of a vertical line can briefly
    # borrow the other arm's value. A three-column median removes these spikes.
    levels = np.median(
        np.lib.stride_tricks.sliding_window_view(np.pad(levels, 1, mode="edge"), 3),
        axis=1,
    )
    k = round(float(np.median(levels[-12:])))
    days = []
    for count in range(1, k + 1):
        indices = np.flatnonzero(levels < count - 0.5)
        if not len(indices):
            raise ValueError("No crossing for a plotted event")
        day = round(float(indices[-1] + 1) * 350 / (X350 - X0), 2)
        days.append(day)
    for j, expected in enumerate(risk):
        t = j * 50
        # A drop on a tick can fall on either side at this raster resolution.
        before = n - sum(d < t - 1 for d in days)
        after = n - sum(d <= t + 1 for d in days)
        if not after <= expected <= before:
            raise ValueError(f"Risk table and figure disagree on day {t}")
    integer_curve = np.rint(levels)
    if np.any(np.diff(integer_curve) < -1) or not np.isfinite(levels).all():
        raise ValueError("Irregular raster survival curve")
    return {"number_at_risk": list(risk), "event_days_approx": days, "event_count": k}


def recover(folder=None):
    panels = {}
    for number, (name, top, bottom, expected_digest) in PANELS.items():
        url = BASE + f"ZECR_A_2257993_F000{number}_OC.jpg"
        if folder:
            raw = (folder / f"fig{number}.jpg").read_bytes()
        else:
            with urlopen(url, timeout=30) as response:
                raw = response.read()
        if hashlib.sha256(raw).hexdigest() != expected_digest:
            raise ValueError("Source figure changed")
        rgb = np.asarray(Image.open(BytesIO(raw)).convert("RGB"), dtype=int)
        red, green, blue = rgb.transpose(2, 0, 1)
        area = (np.arange(rgb.shape[0])[:, None] >= top - 5) & (
            np.arange(rgb.shape[0])[:, None] <= bottom
        )
        colors = [
            (blue - red > 65) & (green - red > 30) & area,
            (red - blue > 80) & (green - blue > 45) & area,
        ]
        arms = [
            read_arm(colors[i], colors[1 - i], top, bottom, risk)
            for i, risk in enumerate(RISK_TABLES[number])
        ]
        panels[name] = {"url": url, "sha256": expected_digest, "arms": arms}
    return panels


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--images", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    record(ROOT / "figures.json", recover(args.images), args.write)

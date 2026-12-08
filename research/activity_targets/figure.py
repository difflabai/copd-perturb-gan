"""Read distinct straight trajectories from the two panels of published Figure 3."""

import argparse
import hashlib
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import requests
from PIL import Image
from source import save

PAPER = "https://pmc-oa-opendata.s3.amazonaws.com/PMC12746748.1/PMC12746748.1.pdf"
SHA = "b141b21b8e421d4d9d2803a353f0367876794c17ad8e0a0c59701e6722b12eab"
# Pixel centers of the baseline and follow-up tick marks, and the highest data region.
PANELS = {"Interv": (1309.5, 2226, 1450), "Cont": (4415.5, 5332, 1050)}
ZERO = 3390.5
SCALE = 15000 / (ZERO - 678.5)


def image_data(cache):
    cache.mkdir(exist_ok=True, parents=True)
    file = cache / "published.pdf"
    if not file.exists():
        r = requests.get(PAPER, timeout=45)
        r.raise_for_status()
        file.write_bytes(r.content)
    assert hashlib.sha256(file.read_bytes()).hexdigest() == SHA
    with TemporaryDirectory() as name:
        prefix = Path(name) / "page"
        subprocess.run(
            ["pdfimages", "-f", "8", "-l", "8", "-j", str(file), str(prefix)],
            check=True,
        )
        return np.asarray(Image.open(prefix.with_name("page-000.jpg")).convert("L"))


def centers(col, top):
    mask = col < 155
    bounds = np.flatnonzero(np.diff(np.r_[False, mask, False])).reshape(-1, 2)
    widths = bounds[:, 1] - bounds[:, 0]
    good = (widths >= 7) & (bounds[:, 0] >= top) & (bounds[:, 0] < ZERO - 7)
    single = bounds[good & (widths <= 24)]
    merged = bounds[good & (widths > 24)]
    return np.sort(
        np.r_[(single.sum(axis=1) - 1) / 2, merged[:, 0] + 8.5, merged[:, 1] - 9.5]
    )


def nearest_centers(groups, predictions):
    found = np.empty_like(predictions)
    for i, group in enumerate(groups):
        k = np.searchsorted(group, predictions[:, i])
        left = group[np.maximum(0, k - 1)]
        right = group[np.minimum(len(group) - 1, k)]
        found[:, i] = np.where(
            abs(left - predictions[:, i]) <= abs(right - predictions[:, i]), left, right
        )
    return found


def traces(im, panel):
    left, right, top = PANELS[panel]
    xx = np.rint(
        np.linspace(left + 0.12 * (right - left), right - 0.12 * (right - left), 61)
    ).astype(int)
    t = (xx - left) / (right - left)
    groups = [centers(im[:, x], top) for x in xx]
    candidates = []
    for i, j in [(0, 60), (5, 55), (10, 48), (15, 51), (1, 38), (19, 58)]:
        y1, y2 = np.meshgrid(groups[i], groups[j])
        slope = (y2 - y1) / (t[j] - t[i])
        base = y1 - slope * t[i]
        candidates.extend(zip(base.ravel(), slope.ravel(), strict=True))
    a = np.unique(np.round(candidates, 1), axis=0)
    ys = a[:, [0]] + a[:, [1]] * t
    offsets = nearest_centers(groups, ys) - ys
    a = a[(abs(offsets) < 5).sum(1) >= 15]
    fits = []
    for base, slope in a:
        for _ in range(4):
            line = base + slope * t
            near = nearest_centers(groups, line[None, :])[0]
            m = abs(near - line) < 6.0
            if m.sum() < 16:
                break
            slope, base = np.polyfit(t[m], near[m], 1)
        line = base + slope * t
        near = nearest_centers(groups, line[None, :])[0]
        dist = abs(near - line)
        support = dist < 4.5
        dark = im[np.clip(np.rint(line).astype(int), 0, len(im) - 1), xx] < 185
        if (
            support.sum() >= 26
            and dark.mean() >= 0.95
            and min(base, base + slope) >= top - 70
            and max(base, base + slope) <= ZERO + 3
        ):
            fits.append(
                (support.sum(), dark.mean(), np.mean(dist[support]), base, base + slope)
            )
    kept = []
    for support, dark, deviation, start, end in sorted(
        fits, key=lambda row: (-row[0], -row[1], row[2])
    ):
        if all(max(abs(start - q[0]), abs(end - q[1])) > 17 for q in kept):
            kept.append((start, end, support, dark))
    return pd.DataFrame(
        [
            {
                "arm": panel,
                "baseline": (ZERO - start) * SCALE,
                "six_months": (ZERO - end) * SCALE,
                "gain": (start - end) * SCALE,
                "aligned_columns": count,
                "dark_fraction": fraction,
            }
            for start, end, count, fraction in sorted(kept, reverse=True)
        ]
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    im = image_data(a.cache)
    d = pd.concat([traces(im, k) for k in PANELS], ignore_index=True)
    print("Detected line candidates", d.arm.value_counts().to_dict())
    save(d, "figure_traces.csv", a.write)

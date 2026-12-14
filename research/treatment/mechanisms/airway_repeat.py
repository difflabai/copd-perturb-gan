"""Read two published follow-up charts. No individual measurements are reconstructed."""

import argparse
import hashlib
import io
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import load_workbook
from PIL import Image

HERE = Path(__file__).resolve().parent
FILES = {
    "joces-138-263487-g2.jpg": "87bc601edfb8709ab2a1345f9223cfda2bfaf00a54d954851cbab0d86ade5402",
    "joces-138-263487-s1.pdf": "c67ef185185749eaac1c9b56794c5d7b9f545d7e616222bb590427b310131681",
    "joces-138-263487-TableS2.xlsx": "5af0b1a07ccc12df5507c071bb1b0b1ee1c8106402d749ba28ff14336136afad",
}
# Left-to-right order in Figure 2A, then y of the Figure S2B color keys in the embedded JPEG.
ORDER = {
    "TYRPHOSTIN AG 1295": 532,
    "AG-1296": 676,
    "Apigenin": 316,
    "Genistein": 819,
    "Indirubin-3'-monooxime": 388,
    "Kenpaullone": 243,
    "PD-98059": 460,
    "Resveratrol": 747,
    "Triacetylresveratrol": 604,
}
# Sample labeled ticks, in pixels. Axes are linear.
FOUR = np.polyfit([160, 125, 90, 55], [0, 100, 200, 300], 1)
SIX = np.polyfit([1187, 899, 612, 325, 37], [100, 120, 140, 160, 180], 1)


def source(folder):
    paths = []
    for filename, digest in FILES.items():
        f = folder / filename
        if hashlib.sha256(f.read_bytes()).hexdigest() != digest:
            raise ValueError("Figure release")
        paths.append(f)
    image, doc, tab = paths
    with tempfile.TemporaryDirectory() as w:
        subprocess.run(
            ["pdfimages", "-j", "-f", "2", "-l", "2", str(doc), str(Path(w) / "panel")],
            check=True,
        )
        raw = (Path(w) / "panel-002.jpg").read_bytes()
    if (
        hashlib.sha256(raw).hexdigest()
        != "8879a48b296cca605586b572b16529573d4bf6a2707cfebdaf28087951aa420e"
    ):
        raise ValueError("Different embedded image")
    a = np.array(Image.open(image).convert("RGB"), dtype=float)
    b = np.array(Image.open(io.BytesIO(raw)).convert("RGB"), dtype=float)
    if a.shape != (788, 711, 3) or b.shape != (1500, 1800, 3):
        raise ValueError("Resolution")
    t = load_workbook(tab, read_only=True, data_only=True)
    lookup = {}
    for row in t["ENZO"].values:
        if not row:
            continue
        _, k, d, um, z = row
        if k in ORDER:
            if d != 1 or (k, um) in lookup or um not in (0.5, 5.0):
                raise ValueError("Source key")
            lookup[k, um] = z
    t.close()
    if len(lookup) != 18:
        raise ValueError("Coverage")
    return a, b, lookup


def bar(a, x, threshold=55, n=6):
    # First row with enough of the saturated bar color. Black donor dots do not count.
    plot = a[47:160, x - 6 : x + 6]
    selected = np.flatnonzero(((plot[:, :, 1] - plot[:, :, 0]) > threshold).sum(1) >= n)
    if not len(selected):
        raise ValueError("Missing bar")
    return int(47 + selected[0])


def slope(img, ref, lo, hi):
    hit = ((img[:1120, lo:hi] - ref) ** 2).sum(2) < 32**2
    y, x = np.nonzero(hit)
    med = np.array([np.median(y[x == i]) for i in np.unique(x)])
    xp = np.unique(x) + lo
    mask = np.isfinite(med)
    for _ in range(5):
        model = np.polyfit(xp[mask], med[mask], 1)
        keep = abs(med - np.polyval(model, xp)) < max(
            4.0, np.median(abs(med - np.polyval(model, xp))) * 3
        )
        if np.array_equal(keep, mask):
            break
        mask = keep
    return (
        np.polyval(model, [377.5, 462.8, 1145.4]),
        np.round(np.std((med - np.polyval(model, xp))[mask]), 2),
        mask.sum(),
    )


def sign(q, lo, hi):
    if not lo <= q <= hi:
        raise ValueError("Reading outside bounds")
    return "higher at 5" if lo > 0 else "higher at 0.5" if hi < 0 else "unresolved"


def estimate(img, reference):
    # Infer the endpoints from the line interiors, excluding donor symbols and overplotted stars.
    left, err0, n0 = slope(img, reference, 399, 443)
    right, err1, n1 = slope(img, reference, 512, 1080)
    if n0 < 35 or n1 < 500 or max(err0, err1) > 2 or abs(left[1] - right[1]) > 4:
        raise ValueError("Unreliable trace")
    return np.r_[left[0], (left[1] + right[1]) / 2, right[2]]


def run(folder, write):
    a, b, lookup = source(folder)
    hits = pd.read_csv(HERE / "function/measured.csv").set_index(
        ["compound", "um"], verify_integrity=True
    )
    lines = []
    for i, (name, key) in enumerate(ORDER.items()):
        pixels = estimate(b, b[key, 1274])
        values = np.polyval(SIX, pixels)
        early = []
        for x in (81.5, 100.7):
            center = round(x + 63.7 * i)
            early.append([bar(a, center, t, n) for t, n in [(55, 6), (35, 4), (65, 6)]])
        bounds = np.array(early)
        four = np.polyval(FOUR, bounds[:, 0])
        fx = np.polyval(FOUR, bounds)
        # Include observed sensitivity to the color cut and an extra two native pixels at each endpoint.
        low = fx[1].min() - fx[0].max() - 4 * abs(FOUR[0])
        high = fx[1].max() - fx[0].min() + 4 * abs(FOUR[0])
        diff4 = four[1] - four[0]
        diff6 = values[2] - values[0]
        h = 10 * abs(SIX[0])
        sign4 = sign(diff4, low, high)
        sign6 = sign(diff6, diff6 - h, diff6 + h)
        state = (
            "unknown"
            if "unresolved" in (sign4, sign6)
            else "agrees"
            if sign4 == sign6
            else "opposes"
        )
        for u in (0.5, 5):
            if (name, u) in hits.index:
                np.testing.assert_allclose(
                    lookup[name, u], hits.at[(name, u), "z"], atol=1e-8
                )
        lines.append(
            {
                "compound": name,
                "screen_05": lookup[name, 0.5],
                "screen_5": lookup[name, 5],
                "four_y05": bounds[0, 0],
                "four_y5": bounds[1, 0],
                "four_05": four[0],
                "four_5": four[1],
                "difference_four": diff4,
                "four_lo": low,
                "four_hi": high,
                "four_order": sign4,
                "six_y05": pixels[0],
                "six_y1": pixels[1],
                "six_y5": pixels[2],
                "six_05": values[0],
                "six_1": values[1],
                "six_5": values[2],
                "difference_six": diff6,
                "six_lo": diff6 - h,
                "six_hi": diff6 + h,
                "six_order": sign6,
                "comparison": state,
            }
        )
    df = pd.DataFrame(lines)
    path = HERE / "function/airway_repeat.csv"
    payload = df.to_csv(index=False, float_format="%.8g", lineterminator="\n")
    if write:
        path.write_text(payload)
    if path.read_text() != payload:
        raise ValueError("Replay")
    print(
        df[["compound", "four_05", "four_5", "six_05", "six_5", "comparison"]]
        .round(1)
        .to_string(index=False)
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    run(a.folder, a.write)

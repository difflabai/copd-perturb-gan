"""Read anonymous marker positions and broad limits from three open-access PLOS plots."""

import argparse
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from PIL import Image
from scipy.ndimage import find_objects, label

HERE = Path(__file__).resolve().parent
URL = "https://journals.plos.org/plosone/article/figure/image"
DIGEST = {
    1: "0936cfd73eebd33c358870d118232b3c72e95c003bf93c306136bdc925d461cd",
    2: "df5d0f3f9a7943b39bb4b8901e3156d6f31aa00988145e9c554e5ba7f0498603",
    6: "ba941eba2934b43a1f31f438930acc4dbf35baa04eb970dad6c1ad92149c6c89",
}
# Plot, x-coordinate on tick, upper and lower y limits, tick values from top.
AXES = {
    "1": (268, 30, 818, [11000, 10000, 9000, 8000, 7000, 6000, 5000]),
    "2A": (80, 38, 260, [3.4, 3.2, 3.0, 2.8, 2.6, 2.4, 2.2]),
    "2B": (562, 38, 258, [5.5, 5.0, 4.5, 4.0, 3.5]),
    "2D": (1525, 38, 259, [4.5, 4.0, 3.5, 3.0]),
    "2E": (79, 430, 647, [4.6, 4.4, 4.2, 4.0, 3.8]),
    "6B": (134, 455, 681, [100, 80, 60, 40, 20, 0]),
}
# Unidentified internal dot centers read visually. Each is used only for a point
# estimate. The outer bounds also let *both* internal dots move to either extreme.
MIDDLE = {
    "1": [(425, 641, [268.5, 329], [616, 667.5])],
    "2A": [
        (104, 133, [108, 109], [88, 93]),
        (181, 209, [133, 133], [92, 99]),
        (257, 286, [185, 187], [133, 142]),
        (334, 363, [199, 202], [154, 166]),
    ],
    "2B": [
        (586, 615, [199, 201], [215, 217]),
        (663, 692, [141, 160], [211, 214]),
        (740, 769, [96, 104], [164, 168]),
        (816, 846, [98, 105], [136, 147]),
    ],
}
PRIMITIVE = {
    "2D": [(1547, 1574), (1619, 1647), (1690, 1718), (1763, 1790)],
    "2E": [(123, 100), (185, 162), (246, 224), (308, 285), (370, 346)],
}
CONDITIONS = {
    "1": ["none"],
    "2A": ["0", "5", "20", "50"],
    "2B": ["0", "5", "20", "50"],
    "2D": ["0%", "1%", "3%", "6%"],
    "2E": ["air", "dilution 1", "dilution 0.5", "dilution 0.2", "dilution 0.1"],
    "6B": ["20"],
}


def save(name, table, write):
    path = HERE / (name + ".csv")
    if write:
        table.to_csv(path, index=False, float_format="%.10g")
    else:
        saved = pd.read_csv(
            path, dtype={k: str for k in ("figure", "condition") if k in table}
        )
        pd.testing.assert_frame_equal(
            table.reset_index(drop=True), saved, check_dtype=False, atol=1e-7, rtol=1e-6
        )


def picture(folder, i):
    file = folder / f"acy{i}.tif"
    if not file.exists():
        response = requests.get(
            URL,
            params={"size": "original", "id": f"10.1371/journal.pone.0266310.g00{i}"},
            timeout=60,
        )
        response.raise_for_status()
        assert hashlib.sha256(response.content).hexdigest() == DIGEST[i]
        folder.mkdir(exist_ok=True, parents=True)
        file.write_bytes(response.content)
    assert hashlib.sha256(file.read_bytes()).hexdigest() == DIGEST[i]
    with Image.open(file) as f:
        return np.asarray(f.convert("RGB"), dtype=np.int16)


def axis(img, key):
    x, lo, hi, ticks = AXES[key]
    v = img[lo:hi, x].max(axis=1) < 154
    groups = find_objects(label(v)[0])
    center = np.array([lo + (g[0].start + g[0].stop - 1) / 2 for g in groups])
    assert len(center) == len(ticks)
    m, b = np.polyfit(center, ticks, 1)
    error = np.max(np.abs((ticks - b) / m - center))
    assert m < 0 and error < 1.2
    return {
        "figure": key,
        "slope": m,
        "intercept": b,
        "ticks": len(center),
        "max_residual_px": error,
    }


def mask(z, treated):
    c = 0 if treated else 2
    return (z[:, :, c] - z[:, :, 2 - c] > 90) & (z[:, :, c] - z[:, :, 1] > 90)


def row(key, condition, drug, method, x, ys, err, inner):
    v = sorted(ys)
    return {
        "figure": key,
        "condition": condition,
        "acy_um": drug,
        "reconstruction": method,
        "column_x": x,
        "count": len(v),
        "donors": len(v) if key != "2E" else 1,
        "error_px": err,
        "any_inner": inner,
        **{f"y{j + 1}": z for j, z in enumerate(v)},
    }


def boxes(images):
    # Marker diameter is about 26–27 pixels in Fig 1 and 9–10 in Fig 2.
    for key, items in MIDDLE.items():
        large = key == "1"
        d, margin, radius = (85, 7, 13) if large else (12, 3, 4.5)
        lo, hi = (120, 720) if large else (62, 235)
        blue, red = [mask(images[int(key[0])], s) for s in (False, True)]
        for condition, (x0, x1, m0, m1) in zip(CONDITIONS[key], items, strict=True):
            for drug, x, middle, region in [(0, x0, m0, blue), (10, x1, m1, red)]:
                cells = region[lo:hi, x - d : x + d + 1]
                nonzero = np.flatnonzero(cells.any(axis=1)) + lo
                a, b = nonzero[0] + radius, nonzero[-1] - radius
                assert a <= min(middle) + margin and b >= max(middle) - margin
                assert all(cells[round(y) - lo].sum() >= 4 for y in middle)
                pts = [a, *np.clip(middle, a, b), b]
                yield row(
                    key, condition, drug, "extrema_and_visual", x, pts, margin, True
                )


def whiskers(images):
    # Two observations per group. Several caps merge into the center bar.
    for key, items in PRIMITIVE.items():
        lo, hi = (70, 235) if key == "2D" else (441, 630)
        blue, red = [mask(images[2], s) for s in (False, True)]
        for condition, (x0, x1) in zip(CONDITIONS[key], items, strict=True):
            for drug, x, z in [(0, x0, blue), (10, x1, red)]:
                widths = z[lo:hi, x - 11 : x + 12].sum(axis=1)
                y = np.flatnonzero(widths) + lo
                bar = np.flatnonzero(widths > 12) + lo
                assert 3 <= len(bar) <= 9
                merged = len(y) <= 10
                pts = [bar.mean()] * 2 if merged else [y.min() + 1, y.max() - 1]
                assert abs(np.mean(pts) - bar.mean()) < 2
                yield row(
                    key,
                    condition,
                    drug,
                    "merged_caps" if merged else "cap_range",
                    x,
                    pts,
                    5,
                    False,
                )


def transport(image):
    # Black point components in 6B, distinct from the colored box and bracket.
    region = image[484:670, 149:342].max(axis=2) < 85
    points = []
    for s in find_objects(label(region)[0]):
        h, w = region[s].shape
        if 3 <= h <= 6 and 3 <= w <= 6:
            points.append(
                [
                    149 + (s[1].start + s[1].stop - 1) / 2,
                    484 + (s[0].start + s[0].stop - 1) / 2,
                ]
            )
    assert len(points) == 12
    for x, drug in zip([172, 220, 269, 318], [0, 0.1, 1, 10], strict=True):
        ys = [y for xx, y in points if abs(xx - x) < 10]
        assert len(ys) == 3
        yield row("6B", "20", drug, "isolated_dots", x, ys, 2, False)


def read(folder, write):
    images = {k: picture(folder, k) for k in DIGEST}
    calibration = pd.DataFrame([axis(images[int(k[0])], k) for k in AXES])
    values = pd.DataFrame([*boxes(images), *whiskers(images), *transport(images[6])])
    assert (
        len(values) == 40
        and not values.duplicated(["figure", "condition", "acy_um"]).any()
    )
    save("calibration", calibration, write)
    save("pixels", values, write)
    print(calibration.round(5).to_string(index=False))
    print(values[values.figure == "6B"].to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    read(args.folder, args.write)

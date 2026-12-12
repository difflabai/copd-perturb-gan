"""Read figures from McCluskey et al. Respir Res (2024), CC BY 4.0, doi:10.1186/s12931-024-02742-0."""

import argparse
import hashlib
import itertools
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

HERE = Path(__file__).resolve().parent
MAIN = "391562ca3ca8c5b9182f00e3d3cdc318a0f5e72235cc7a023e23d1b3b60694c2"
SUPP = "49def2c39a9d2b987a01beb9c0e4595e32a71c3e59c6304ffcdb7c95573a8f3e"
TAGS = ["normal", "vehicle", "quercetin"]
# Unlabelled dots on Figure 1, start coordinates only. Fit circle centers
# in small windows. Order within a group carries no subject information.
DOTS = [
    [(297, 146), (419, 176), (297, 199), (358, 211), (419, 220), (297, 231)],
    [(648, 286), (587, 321), (526, 326), (648, 330), (648, 390), (526, 393)],
    [(815, 154), (754, 170), (754, 238), (876, 241), (876, 276), (754, 302)],
]


def figures(folder):
    a = folder / "PMC10926630.1.pdf"
    b = folder / "12931_2024_2742_MOESM1_ESM.pdf"
    for path, sha in [(a, MAIN), (b, SUPP)]:
        assert hashlib.sha256(path.read_bytes()).hexdigest() == sha
    with tempfile.TemporaryDirectory() as tmp:

        def page(k):
            p = Path(tmp) / str(k)
            subprocess.run(
                ["pdfimages", "-png", "-f", str(k), "-l", str(k), str(a), str(p)],
                check=True,
            )
            return np.asarray(Image.open(str(p) + "-000.png").convert("L"))

        subprocess.run(
            [
                "pdftoppm",
                "-singlefile",
                "-png",
                "-f",
                "24",
                "-l",
                "24",
                "-r",
                "224",
                str(b),
                tmp + "/dose",
            ],
            check=True,
        )
        dose = np.asarray(Image.open(tmp + "/dose.png").convert("L"))
        assert dose.shape == (2620, 1852)
        return page(5), page(8), dose


def circle(z, x, y):
    # Compare the fraction of dark pixels on a ring with that on two flanks.
    j, i = np.mgrid[-24:25, -24:25]
    region = 1 - z[y - 24 : y + 25, x - 24 : x + 25] / 255

    def quality(offset):
        dx, dy = offset
        r = np.hypot(i - dx, j - dy)
        return (
            region[(r > 14.5) & (r < 17.5)].mean()
            - region[(r > 9) & (r < 13) | (r > 19) & (r < 22)].mean()
        )

    center = max(itertools.product(np.arange(-3, 3.5, 0.5), repeat=2), key=quality)
    if quality(center) < 0.53:
        raise ValueError((x, y, center, quality(center)))
    return y + center[1]


def bar(z, x, approx, radius):
    strip = z[approx - radius : approx + radius + 1, x[0] : x[1]]
    score = (strip < 165).sum(1)
    ix = np.flatnonzero(score > 0.78 * strip.shape[1])
    assert len(ix) and (ix.max() - ix.min()) <= 6, (x, approx, score)
    return float(ix.mean() + approx - radius)


def bounds(x, y, error):
    # For each possible pairing, count both certain and possible improvements.
    n = list(itertools.permutations(y))
    diff = np.asarray(n) - np.array(x)[None, :]
    return {
        "worst_count": (diff > 2 * error).sum(1).min(),
        "best_count": (diff > -2 * error).sum(1).max(),
        "allocations": len(n),
    }


def gap(x):
    a, b, c = x
    assert a > b
    return (c - b) / (a - b)


def summary(g, points):
    rows = []
    for method, x in g.items():
        for pixels in [0, 2, 4]:
            error = pixels * 1000 / (558.5 - 49.5)
            vals = [
                gap(x + np.array(z) * error)
                for z in itertools.product([-1, 1], repeat=3)
            ]
            a, b, c = x
            rows.append(
                {
                    "method": method,
                    "error_px": pixels,
                    **dict(zip(TAGS, x, strict=True)),
                    "increase": c - b,
                    "remaining": a - c,
                    "fraction": gap(x),
                    "low": min(vals),
                    "high": max(vals),
                    **(
                        bounds(points[1], points[2], error)
                        if method == "dot_median"
                        else {}
                    ),
                }
            )
    return pd.DataFrame(rows)


def ter(z):
    assert z.shape == (646, 974)

    def value(y):
        return (558.5 - np.array(y)) * 1000 / 509

    dots = value([[circle(z, x, y) for x, y in group] for group in DOTS])
    line = value(
        [
            bar(z, x, y, 4)
            for x, y in [((283, 435), 198), ((511, 663), 345), ((740, 891), 234)]
        ]
    )
    g = {
        "dot_median": np.median(dots, axis=1),
        "dot_mean": dots.mean(axis=1),
        "printed_line": line,
    }
    data = pd.DataFrame(
        [
            {"group": tag, "order_by_value": i + 1, "ohm_cm2": val}
            for tag, group in zip(TAGS, dots, strict=True)
            for i, val in enumerate(sorted(group))
        ]
    )
    return summary(g, dots), data


def cytokines(z):
    # Approximate tops of bars, not the overprinted individual observations.
    assert z.shape == (898, 1488)
    out = []
    for label, v, a, b, coords in [
        (
            "IL8",
            8000,
            700.5,
            123.5,
            [((255, 325), 581), ((370, 440), 363), ((486, 556), 559)],
        ),
        (
            "IL6",
            500,
            696,
            119.5,
            [((1142, 1212), 639), ((1254, 1324), 383), ((1373, 1438), 602)],
        ),
    ]:
        for group, (xx, yy) in zip(TAGS, coords, strict=True):
            if label == "IL6" and group == "normal":
                # Left bar obscured by overlapping circles. Keep only a range.
                rows = (632, 653)
            else:
                center = bar(z, xx, yy, 3)
                rows = (center - 3, center + 3)
            val = (a - np.array(rows)) / (a - b) * v
            out.append(
                {
                    "cytokine": label,
                    "group": group,
                    "estimate_pg_ml": val.mean(),
                    "low": val.min(),
                    "high": val.max(),
                }
            )
    return pd.DataFrame(out)


def dose(z):
    out = []
    for label, c0, step, cluster, w, base, top, high, groups in [
        (
            "TER",
            563,
            44,
            248.4,
            26,
            986,
            332,
            800,
            ["normal", "COPD", "vehicle", "0.1", "1"],
        ),
        (
            "LDH",
            557,
            38.2,
            254.7,
            22,
            2083,
            1412,
            4,
            ["normal", "COPD", "vehicle", "0.1", "1", "5"],
        ),
    ]:
        for i, day in enumerate([4, 6, 8, 10]):
            for j, group in enumerate(groups):
                x = round(c0 + i * cluster + j * step)
                # Center and outside of bar have error lines. Pool across width.
                data = z[top:base, x - w // 2 : x + w // 2]
                hits = (data < 231).mean(1) > 0.73
                wins = np.flatnonzero(hits)
                assert len(wins), (label, day, group)
                y = top + wins[-1]
                # Locate upper edge of final contiguous run of fill. A white
                # healthy-reference bar has a border but no fill.
                if group == "normal":
                    # The highest dark patch can be the legend. Follow
                    # upward from the axis to the closest inner border.
                    y = top + wins[wins < base - top - 4][-1]
                    while y > top and hits[y - top - 1]:
                        y -= 1
                else:
                    while y > top and hits[y - top - 1]:
                        y -= 1
                value = (base - y) * high / (base - top)
                out.append(
                    {
                        "measure": label,
                        "day": day,
                        "group_or_nominal_uM": group,
                        "bar_y": y,
                        "estimate": value,
                        "two_pixels": 2 * high / (base - top),
                    }
                )
    return pd.DataFrame(out)


def staining():
    # Manual approximate transcriptions of tiny positive-gate labels in
    # Supplementary Figure 2 grouped by marker, visually read left to right.
    # Use explicit stress margins for hard-to-read last digits. No pair joins.
    panels = {
        "MUC5AC": (
            [
                [15.4, 23.1, 14.5, 17.9, 21.7, 16.6],
                [19.4, 19.7, 30.3, 32.3, 24.5, 25.2],
                [17.1, 17.5, 19.1, 20.1, 22.1, 20.8],
            ],
            [15.53, 26.88, 19.71],
        ),
        "acetylated_tubulin": (
            [
                [47.9, 49.1, 47.5, 51.6, 47.2, 40.0],
                [34.5, 33.9, 26.7, 32.9, 27.7, 27.9],
                [44.6, 39.8, 32.0, 44.5, 40.3, 43.9],
            ],
            [44.98, 26.49, 34.53],
        ),
    }
    data = []
    for marker, (numbers, table) in panels.items():
        for g, x, t in zip(TAGS, numbers, table, strict=True):
            data.append(
                {
                    "marker": marker,
                    "group": g,
                    "gates": len(x),
                    "approximate_mean": np.mean(x),
                    "sd": np.std(x, ddof=1),
                    "table1_mean": t,
                    "difference": np.mean(x) - t,
                }
            )
    out = pd.DataFrame(data)
    for marker, g in out.groupby("marker", sort=False):
        vehicle = g.loc[g.group == "vehicle", "approximate_mean"].item()
        delta = g.approximate_mean - vehicle
        for margin in [1, 3]:
            out.loc[g.index, f"direction_fixed_at_{margin}pp"] = abs(delta) > 2 * margin
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    f1, f4, s1 = figures(args.folder)
    comparison, dots = ter(f1)
    for name, frame in [
        ("barrier", comparison),
        ("dots", dots),
        ("dose", dose(s1)),
        ("cytokines", cytokines(f4)),
        ("gates", staining()),
    ]:
        path = HERE / (name + ".csv")
        text = frame.to_csv(index=False, lineterminator="\n", float_format="%.9g")
        if args.write:
            path.write_text(text)
        else:
            assert path.read_text() == text
        if name in ["barrier", "cytokines"]:
            print(frame.to_string(index=False))

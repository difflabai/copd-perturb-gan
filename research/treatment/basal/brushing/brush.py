"""Recover approximate group contrasts from the reported airway brushing figures."""

import argparse
import hashlib
import itertools
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from scipy.stats import ttest_rel, wilcoxon

HERE = Path(__file__).resolve().parent
PDF = "391562ca3ca8c5b9182f00e3d3cdc318a0f5e72235cc7a023e23d1b3b60694c2"
N_PERM = 330


def figures(source):
    assert hashlib.sha256(source.read_bytes()).hexdigest() == PDF
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(
            ["pdfimages", "-f", "10", "-l", "11", "-png", str(source), tmp + "/fig"],
            check=True,
        )
        images = {}
        for k, shape in zip([6, 7], [(2380, 2008), (2272, 1488)], strict=True):
            with Image.open(f"{tmp}/fig-{k - 6:03d}.png") as im:
                img = np.asarray(im).copy()
            assert img.shape == shape
            images[k] = img
    return images


def endpoints():
    rows = {}
    for line in (HERE / "endpoints.txt").read_text().splitlines():
        name, body = line.split(" ", 1)
        segments = body.split(" / ")
        assert [len(s.split()) for s in segments] == [4, 7]
        pts = np.array(
            [list(map(float, item.split(":"))) for item in body.split() if item != "/"]
        )
        assert pts.shape == (11, 2) and name not in rows
        rows[name] = pts
    return rows


def check(img, x0, x1, points):
    # Sample the interior of each connector outside the circles and squares.
    x = np.arange(x0 + 17, x1 - 16)
    y = points[:, 0, None] + (points[:, 1] - points[:, 0])[:, None] * (x - x0) / (
        x1 - x0
    )
    strength = 1 - img[np.rint(y).astype(int), x].astype(float) / 255
    separation = np.sort(abs(y[:, :, None] - y.T[None, :, :]), axis=2)[:, :, 1]
    distinct = (separation > 2.4).mean(axis=1)
    return float(strength.mean(axis=1).min()), float(distinct.min())


def value(r, pix):
    x = r.top_label + (pix - r.top) * (r.bottom_label - r.top_label) / (
        r.bottom - r.top
    )
    if r.gene == "TGFB":
        return x
    return 10**x


def relabelings():
    mat = np.full((N_PERM, 11), 1 / 7)
    for i, indices in enumerate(itertools.combinations(range(11), 4)):
        mat[i, list(indices)] = -1 / 4
    assert np.allclose(mat.sum(1), 0)
    return mat


def estimate(x, weights):
    # x axis order is reading, person within that panel, visit.
    control = x[:, :4].mean(axis=1)
    treated = x[:, 4:].mean(axis=1)
    log2_ratio = np.log2(treated[:, 1] / treated[:, 0]) - np.log2(
        control[:, 1] / control[:, 0]
    )
    null = (x[:, :, 1] - x[:, :, 0]) @ weights.T
    p = (np.abs(null) >= np.abs(null[:, [0]]) - 1e-12).mean(axis=1)
    estimate = null[:, 0] / x[:, :, 0].mean(axis=1)
    return {"log_ratio": log2_ratio, "scaled_change": estimate, "perm_p": p}


def holm(p):
    p = np.asarray(p)
    order = p.argsort()
    out = np.empty_like(p, dtype=float)
    out[order] = np.minimum(
        1, np.maximum.accumulate(p[order] * np.arange(len(p), 0, -1))
    )
    return out


def analyze(source):
    img = figures(source)
    axes = pd.read_csv(HERE / "axes.csv")
    pts = endpoints()
    assert len(axes) == len(pts) == 13 and set(axes.figure) == set(pts)
    weights = relabelings()
    rows = []
    quality = []
    rng = np.random.default_rng(20261212)
    for r in axes.itertuples():
        points = pts[r.figure]
        values = value(r, points)
        resolved = True
        for name, sl, old, x0, x1 in [
            ("placebo", slice(4), r.control_p, r.control_x0, r.control_x1),
            ("quercetin", slice(4, None), r.treated_p, r.q_x0, r.q_x1),
        ]:
            line, distinct = check(img[int(r.figure[0])], x0, x1, points[sl])
            assert line > 0.85
            if distinct < 0.1:
                resolved = False
            a, b = values[sl].T
            quality.append(
                {
                    "gene": r.gene,
                    "arm": name,
                    "min_dark": line,
                    "min_distinct": distinct,
                    "n": len(a),
                    "before": a.mean(),
                    "after": b.mean(),
                    "published_within": old,
                    "approx_paired_t": ttest_rel(b, a).pvalue,
                    "approx_signed_rank": wilcoxon(b - a).pvalue,
                }
            )
        shifted = points + rng.uniform(-3, 3, size=(10000, 11, 2))
        readings = value(r, np.concatenate([points[None], shifted]))
        assert np.all(readings > 0)
        est = estimate(readings, weights)
        rec = {"figure": r.figure, "gene": r.gene, "separable": resolved}
        for key, x in est.items():
            if not resolved and key == "perm_p":
                x[:] = np.nan
            rec[key] = x[0]
            rec[key + "_sensitivity_low"], rec[key + "_sensitivity_high"] = np.quantile(
                x[1:], [0.025, 0.975]
            )
        rows.append(rec)
    result = pd.DataFrame(rows)
    # Keep all 13 in the family. Do not impute support for unresolved markers.
    result["holm"] = holm(result.perm_p.fillna(1))
    result.loc[~result.separable, "holm"] = np.nan
    return {"changes": result, "readback": pd.DataFrame(quality)}


def publish(tables, write):
    for name, d in tables.items():
        path = HERE / (name + ".csv")
        if write:
            d.to_csv(path, index=False, float_format="%.9g")
        else:
            pd.testing.assert_frame_equal(
                d.reset_index(drop=True),
                pd.read_csv(path),
                check_dtype=False,
                rtol=1e-6,
                atol=1e-8,
            )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    t = analyze(args.pdf)
    print(
        t["changes"][["gene", "log_ratio", "scaled_change", "perm_p", "holm"]]
        .round(4)
        .to_string(index=False)
    )
    publish(t, args.write)

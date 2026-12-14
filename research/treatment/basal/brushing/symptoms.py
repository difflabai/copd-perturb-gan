"""Estimate the between-arm contrast in Figure 3 without joining to any brushing records."""

import argparse
import hashlib
import itertools
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from scipy.stats import fisher_exact

from brush import holm, publish

SHA = "a33854630bf764a0ffe75ab77b3ca53e7767c643470e428423489850d197df27"
# Axis min/max correspond to individual percent changes. Positive terms
# below refer to improved symptoms (lower CAT) and higher FEV1% predicted.
PANELS = {
    "CAT": (
        -1,
        100,
        179,
        810,
        495,
        [284, 355, 425, 496, 568, 638, 708, 780, 851, 921, 993, 1064, 1134],
        [438, 495, 669, 480, 236, 576, 658, 615, 551, 551, 509, 713, 394],
    ),
    "FEV1_percent_predicted": (
        1,
        20,
        1123,
        1749,
        1437,
        [294, 364, 435, 506, 576, 647, 718, 788, 858, 930, 1001, 1071, 1142],
        [1332, 1650, 1317, 1448, 1253, 1379, 1270, 1425, 1425, 1509, 1479, 1425, 1348],
    ),
}


def read(source):
    assert hashlib.sha256(source.read_bytes()).hexdigest() == SHA
    with Image.open(source) as im:
        assert im.size == (1200, 1814)
        pix = np.asarray(im.convert("L"))
    data = {}
    checks = []
    for name, (sign, span, top, bottom, zero, xs, ys) in PANELS.items():
        assert abs((bottom + top) / 2 - zero) <= 1
        assert len(xs) == len(ys) == 13
        z = np.array(ys, dtype=float)
        # Independently locate horizontal bar ends, excluding the outline sides.
        for j, (x, y) in enumerate(zip(xs, ys, strict=True)):
            strength = 1 - pix[y - 4 : y + 5, x - 11 : x + 12].mean(axis=1) / 255
            error = np.argmax(strength) - 4
            assert abs(error) <= 1 and strength.max() > 0.47, (
                name,
                y,
                error,
                strength.max(),
            )
            checks.append(
                {
                    "panel": name,
                    "x": x,
                    "endpoint_y": y,
                    "delta_pixels": error,
                    "darkness": strength.max(),
                    "at_axis": y == zero,
                    "group": "control" if j < 4 else "quercetin",
                }
            )
        scale = 2 * span / (bottom - top)
        data[name] = (sign * (zero - z) * scale, scale)
    return data, pd.DataFrame(checks)


def learning(c, q):
    """Leave one person per arm out. Jointly balance arms in each loss."""
    a = c[..., :, None]
    b = q[..., None, :]
    s = c.sum(axis=-1)[..., None, None]
    t = q.sum(axis=-1)[..., None, None]
    pred_c = (s - a) / (c.shape[-1] - 1)
    pred_q = (t - b) / (q.shape[-1] - 1)
    pooled = (s + t - a - b) / (q.shape[-1] + c.shape[-1] - 2)
    mse = ((a - pred_c) ** 2 + (b - pred_q) ** 2).mean(axis=(-1, -2)) / 2
    shared = ((a - pooled) ** 2 + (b - pooled) ** 2).mean(axis=(-1, -2)) / 2
    zero = (a * a + b * b).mean(axis=(-1, -2)) / 2
    return mse, shared, zero


def allocations(n, control):
    options = list(itertools.combinations(range(n), control))
    mask = np.zeros((len(options), n), dtype=bool)
    for i, ids in enumerate(options):
        mask[i, list(ids)] = True
    return (
        np.where(mask, -1 / control, 1 / (n - control)),
        np.array(options),
        np.stack([np.flatnonzero(~z) for z in mask]),
    )


def measure(y, nc):
    w, c, q = allocations(len(y), nc)
    d = w @ y
    p = np.mean(np.abs(d) >= abs(d[0]) - 1e-10)
    mse, pool, zero = learning(y[c], y[q])
    diff = pool - mse
    return {
        "control": np.mean(y[:nc]),
        "treated": np.mean(y[nc:]),
        "mean_advantage": d[0],
        "median_advantage": np.median(y[nc:]) - np.median(y[:nc]),
        "allocations": len(w),
        "mean_p": p,
        "group_mse": mse[0],
        "pooled_mse": pool[0],
        "zero_mse": zero[0],
        "error_reduction": diff[0],
        "error_p": (diff >= diff[0] - 1e-10).mean(),
    }


def count(a, b):
    def exact(controls):
        return fisher_exact([[a, 9 - a], [controls[0], controls[1]]]).pvalue

    return {
        "q_up": a,
        "p_up": b,
        "any_p": exact((b, 4 - b)),
        "p_missing_increase": exact((b + 1, 4 - b)),
        "p_missing_other": exact((b, 5 - b)),
    }


def run(source):
    values, check = read(source)
    rows = []
    sensitivity = []
    rng = np.random.default_rng(20261212)
    w, _, _ = allocations(13, 4)
    assert w.shape == (715, 13)
    for name, (y, scale) in values.items():
        a, b = int((y[4:] > 0).sum()), int((y[:4] > 0).sum())
        assert (a, b) == (7, 1 if name == "CAT" else 2)
        point = measure(y, 4)
        omitted = [measure(np.delete(y, i), 4 - int(i < 4)) for i in range(13)]
        shifted = y + rng.uniform(-2, 2, (10000, 13)) * scale
        changes = shifted @ w.T
        tests = np.mean(np.abs(changes) >= np.abs(changes[:, [0]]) - 1e-10, axis=1)
        low, high = np.quantile(changes[:, 0], [0.025, 0.975])
        lp, hp = np.quantile(tests, [0.025, 0.975])
        rows.append(
            {
                "panel": name,
                **point,
                **count(a, b),
                "omit_min": min(t["mean_advantage"] for t in omitted),
                "omit_max": max(t["mean_advantage"] for t in omitted),
                "digit_low": low,
                "digit_high": high,
                "p_low": lp,
                "p_high": hp,
            }
        )
        if name == "CAT":
            # No visible bar on the second placebo tick. The published count
            # excludes an improvement there. Show the result if it was missing.
            sensitivity.append(
                {
                    "panel": name,
                    "assumption": "missing_slot",
                    **measure(np.delete(y, 1), 3),
                }
            )
            for label, v in [
                ("worse_as_other_placebo", min(y[:4])),
                ("no_change", 0),
                ("worse_at_axis_limit", -100.0),
            ]:
                z = y.copy()
                z[1] = v
                sensitivity.append(
                    {"panel": name, "assumption": label, **measure(z, 4)}
                )
    out = pd.DataFrame(rows)
    for key in ["mean_p", "error_p", "any_p"]:
        out[key + "_holm"] = holm(out[key])
    return {"symptoms": out, "slot": pd.DataFrame(sensitivity), "readbars": check}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("image", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    result = run(args.image)
    print(result["symptoms"].set_index("panel").round(4).T)
    print(result["slot"][["assumption", "mean_advantage", "mean_p"]].round(3))
    publish(result, args.write)

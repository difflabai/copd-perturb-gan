"""Check marker extraction using a circular template, source bounds and trial arithmetic."""

import argparse
import json
import tempfile
from pathlib import Path
from urllib.request import urlopen

import numpy as np
from cultures import t_box, t_values
from PIL import Image
from prediction import ROOT, save, scans
from profiles import FIG, IDS, TOP, X_BOUNDS, Y_BOUNDS
from scipy import ndimage
from scipy.cluster.hierarchy import fclusterdata
from scipy.optimize import linear_sum_assignment, minimize
from scipy.signal import fftconvolve
from scipy.spatial.distance import cdist
from scipy.stats import t

# Independently read first/last labeled ticks from the original raster.
X_TICKS = [(158, 448), (557, 846), (958, 1247), (1357, 1646)]
Y_TICKS = [
    [(99, 331, 50), (133, 326, 30), (118, 310, 44), (132, 323, 32)],
    [(425, 618, 44), (416, 609, 44), (398, 629, 36), (425, 618, 40)],
    [(730, 922, 32), (724, 920, 28), (705, 938, 16), (725, 919, 32)],
    [(1016, 1247, 34), (1033, 1227, 2), (997, 1229, 48), (1007, 1239, 50)],
]


def alternate(file):
    rgb = np.array(Image.open(file).convert("RGB"))
    blue = (rgb[:, :, 0] < 130) & (rgb[:, :, 1] > 150) & (rgb[:, :, 2] > 200)
    yy, xx = np.mgrid[-12:13, -12:13]
    r2 = yy**2 + xx**2
    core = (r2 <= 49).astype(float)
    ring = ((r2 >= 121) & (r2 <= 144)).astype(float)
    field = fftconvolve(blue, core / core.sum() - ring / ring.sum(), mode="same")
    peaks = (field == ndimage.maximum_filter(field, 15)) & (field > 0.65)
    orig = {}
    for phase in ("initial", "extension"):
        for i, rows in scans(phase).items():
            orig.setdefault(i, []).extend(
                [[r["pixel_x"], r["pixel_y"], r["day"], r["density"]] for r in rows]
            )
    new = {}
    displacement = []
    for row, (y0, y1) in enumerate(Y_BOUNDS):
        for col, (x0, x1) in enumerate(X_BOUNDS):
            pid = IDS[row][col]
            y, x = np.nonzero(peaks[y0:y1, x0 + 1 : x1])
            coords = np.column_stack((x + x0 + 1, y + y0))
            clusters = (
                fclusterdata(coords, 7, criterion="distance")
                if len(coords) > 1
                else [1]
            )
            points = np.array(
                [
                    coords[np.asarray(clusters) == g].mean(axis=0)
                    for g in np.unique(clusters)
                ]
            )
            obs = np.array(orig[pid])
            assert len(points) == len(obs), (pid, len(points), len(obs))
            distances = cdist(obs[:, :2], points)
            a, b = linear_sum_assignment(distances)
            assert np.max(distances[a, b]) < 4
            pts = points[b]
            xlo, xhi = X_TICKS[col]
            ylo, yhi, bottom = Y_TICKS[row][col]
            day = (pts[:, 0] - xlo) * 1500 / (xhi - xlo)
            density = TOP[row][col] + (pts[:, 1] - ylo) * (bottom - TOP[row][col]) / (
                yhi - ylo
            )
            displacement.extend(
                np.column_stack(
                    (abs(day - obs[:, 2]), abs(density - obs[:, 3]))
                ).tolist()
            )
            new[pid] = np.column_stack((day, density))
    results = json.loads((ROOT / "results.json").read_text())
    frozen = json.loads((ROOT / "forecasts.json").read_text())
    errors = {name: [] for name in ("persistence", "primary_3000", "individual")}
    ids = set()
    for pid, vis in new.items():
        early = vis[vis[:, 0] <= 750]
        target = vis[(vis[:, 0] >= 1260) & (vis[:, 0] <= 1560)]
        if not len(target):
            continue
        start = early[np.argmin(abs(early[:, 0] - 720))]
        if abs(start[0] - 720) > 60:
            continue
        end = target[np.argmin(abs(target[:, 0] - 1440))]
        slopes = frozen[str(pid)]["slopes"].copy()
        slopes["individual"] = np.polyfit(early[:, 0] / 365.25, early[:, 1], 1)[0]
        for m, entries in errors.items():
            entries.append(
                abs(start[1] + (end[0] - start[0]) * slopes[m] / 365.25 - end[1])
            )
        ids.add(pid)
    assert ids == {r["id"] for r in results["people"]}
    maximum = np.max(displacement, axis=0)
    return {
        "matched_markers": len(displacement),
        "max_difference_days": maximum[0],
        "max_difference_density": maximum[1],
        "same_complete_people": len(ids),
        "alternate_mae_with_frozen_generated_slopes": {
            k: np.mean(v) for k, v in errors.items()
        },
    }


def verify():
    rng = np.random.default_rng(41)
    # Compare the analytic optimum with numerical constrained optimization over boxes.
    for _ in range(32):
        lo = rng.uniform(-0.4, 1, 5)
        hi = lo + rng.uniform(0.01, 0.15, 5)
        if lo.mean() <= 0 or max(lo) <= min(hi):
            continue
        bounds = t_box(lo, hi)
        fit = minimize(
            lambda v: -t_values(v),
            (lo + hi) / 2,
            bounds=list(zip(lo, hi, strict=True)),
            method="SLSQP",
            options={"ftol": 1e-12},
        )
        np.testing.assert_allclose(-fit.fun, bounds[1], rtol=1e-6, atol=1e-7)
    data = json.loads((ROOT / "culture_bounds.json").read_text())
    for k, panel in data.items():
        rows = panel["pixel_sensitivity"]
        chosen = next(
            r
            for r in rows
            if r["radius"] == 2
            and r["improvement_threshold_pp"] == 0.25
            and not r["use_single_star_band"]
        )
        assert chosen["improving_pairs"][0] == (2 if k == "intact" else 4)
    # Cauchy–Schwarz: three positive changes among five give t <= sqrt(6).
    assert np.sqrt(6) < t.ppf(0.975, 4)
    for file in (ROOT / "weights").glob("*.npz"):
        with np.load(file, allow_pickle=False) as z:
            np.testing.assert_allclose(
                z["draws"].mean(axis=(1, 2), dtype=np.float64) * z["scale"]
                + z["center"],
                z["slope_3000"],
            )
    assert len(list((ROOT / "weights").glob("*.npz"))) == 16


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--figure", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        file = a.figure or Path(tmp) / "figure.tif"
        if not a.figure:
            with urlopen(FIG, timeout=30) as response:
                file.write_bytes(response.read())
        save("digitization.json", alternate(file), a.write)
    verify()
    print(
        "Verified independent CT markers and calibration, culture bounds, and all learned readouts"
    )

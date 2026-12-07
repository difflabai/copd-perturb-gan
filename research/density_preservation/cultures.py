"""Bound responding culture pairs across marker uncertainty and all 5! matchings."""

import argparse
import hashlib
import itertools
import subprocess
import tempfile
from pathlib import Path
from urllib.request import urlopen

import numpy as np
from PIL import Image
from prediction import save
from scipy.stats import binom, t

PDF = "https://pmc-oa-opendata.s3.amazonaws.com/PMC11937367.1/PMC11937367.1.pdf"
PANELS = {
    "intact": {
        "page": 7,
        "origin": [1056, 1146],
        "axis": [376, 35, 3],
        "x_axis": 148,
        "control": [[236, 137], [236, 195], [236, 210], [236, 225], [236, 244]],
        "treated": [[368, 73], [368, 163], [362, 176], [375, 180], [368, 210]],
    },
    "fragment": {
        "page": 9,
        "origin": [1496, 282],
        "axis": [309, 39, 5],
        "x_axis": 101,
        "control": [[165, 220], [175, 224], [170, 230], [170, 238], [170, 246]],
        "treated": [[263, 186], [274, 186], [285, 190], [274, 192], [274, 231]],
    },
}
CORNERS = np.asarray(list(itertools.product((0, 1), repeat=5)), dtype=bool)


def verify_pixels(panel, path, tmp):
    page = str(panel["page"])
    prefix = tmp / ("page" + page)
    subprocess.run(
        ["pdfimages", "-f", page, "-l", page, "-png", str(path), str(prefix)],
        check=True,
    )
    raster = np.array(Image.open(str(prefix) + "-000.png").convert("RGB"), dtype=int)
    ox, oy = panel["origin"]
    for key in ("control", "treated"):
        for x, y in panel[key]:
            patch = raster[oy + y - 2 : oy + y + 3, ox + x - 2 : ox + x + 3]
            r, g, b = patch.transpose(2, 0, 1)
            colored = (
                ((r - g > 20) & (g < 90) & (b > g + 20))
                if key == "control"
                else ((b - r > 40) & (g - r > 20) & (r < 110))
            )
            assert colored.sum() >= 3, (page, x, y)
    for y in panel["axis"][:2]:
        x = panel["x_axis"] - 4
        assert (raster[oy + y - 1 : oy + y + 2, ox + x].max(axis=1) < 80).any()


def t_values(d):
    return d.mean(axis=-1) * np.sqrt(5) / np.maximum(d.std(axis=-1, ddof=1), 1e-12)


def t_box(lo, hi):
    # For positive mean, t superlevel sets are convex, so a minimum occurs at a corner.
    corners = np.where(CORNERS, hi, lo)
    values = t_values(corners)
    low, high = min(values), max(values)
    # Maximizing sum(x)/||x|| has free coordinates at a common z=sum(x²)/sum(x).
    # Bound coordinates are clipped to their intervals. Examine each clipping regime.
    breaks = np.unique(np.r_[lo, hi])
    for a, b in itertools.pairwise(breaks):
        mid = (a + b) / 2
        clipped = np.clip(mid, lo, hi)
        fixed = clipped[clipped != mid]
        if not len(fixed):
            if mid > 0:
                high = float("inf")
        elif fixed.sum() > 0:
            z = (fixed @ fixed) / fixed.sum()
            if a <= z <= b:
                high = max(high, float(t_values(np.clip(z, lo, hi))))
    return low, high


def bounds(panel, radius, cutoff, upper_p_band):
    control = np.array(panel["control"])[:, 1]
    treated = np.array(panel["treated"])[:, 1]
    zero, top, units = panel["axis"]
    scale = (zero - top) / units
    # Independent +/- radius uncertainty on tick centers is a conservative scale envelope.
    threshold_lo = cutoff * (scale - 2 * radius / units)
    threshold_hi = cutoff * (scale + 2 * radius / units)
    low_t = t.ppf(0.975, 4)
    upper_t = t.ppf(0.995, 4) if upper_p_band else np.inf
    counts = []
    admissible = 0
    for order in itertools.permutations(treated):
        diff = control - order
        lo, hi = diff - 2 * radius, diff + 2 * radius

        def compatible(lower, upper):
            if any(lower > upper):
                return False
            low, high = t_box(lower, upper)
            return high >= low_t and low <= upper_t

        if not compatible(lo, hi):
            continue
        admissible += 1
        outcomes = []
        for mask in CORNERS:
            # Include the boundary in both classes so ties give conservative bounds.
            lower = np.where(mask, np.maximum(lo, threshold_lo), lo)
            upper = np.where(mask, hi, np.minimum(hi, threshold_hi))
            if compatible(lower, upper):
                outcomes.append(int(mask.sum()))
        counts += outcomes
    return {
        "compatible_index_permutations": admissible,
        "improving_pairs": [min(counts), max(counts)],
    }


def audit(file):
    if (
        hashlib.sha256(file.read_bytes()).hexdigest()
        != "adf33bbf7a4deaa7c540cd0bb16895a3fd93b99216396018f97dcaa11c540586"
    ):
        raise ValueError("Different osteoglycin article PDF")
    out = {}
    with tempfile.TemporaryDirectory() as tmp:
        for name, panel in PANELS.items():
            verify_pixels(panel, file, Path(tmp))
            zero, top, units = panel["axis"]
            means = [
                float(
                    (zero - np.mean(np.array(panel[key])[:, 1])) * units / (zero - top)
                )
                for key in ("control", "treated")
            ]
            out[name] = {
                "plotted_means": means,
                "comparison": "five paired culture observations",
                "pixel_sensitivity": [],
            }
            for radius, cut, band in itertools.product(
                (0, 1, 2), (0, 0.25), (False, True)
            ):
                out[name]["pixel_sensitivity"].append(
                    {
                        "radius": radius,
                        "improvement_threshold_pp": cut,
                        "use_single_star_band": band,
                        **bounds(panel, radius, cut, band),
                    }
                )
    return out


def replication_design():
    # New independent donors and a single primary response definition.
    for n in range(1, 101):
        critical = next(
            (k for k in range(n + 1) if binom.sf(k - 1, n, 0.5) <= 0.025), n + 1
        )
        power = binom.sf(critical - 1, n, 0.8)
        if power >= 0.8:
            return {
                "primary": "Fragment versus matched vehicle, donor-level gain above 0.25 percentage points in colony-forming efficiency",
                "new_independent_donors": n,
                "required_responses": critical,
                "null_response_fraction": 0.5,
                "assumed_response_fraction": 0.8,
                "type_I_error": float(binom.sf(critical - 1, n, 0.5)),
                "power": float(power),
            }
    raise ValueError("No feasible replication design")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pdf", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        path = a.pdf or Path(tmp) / "source.pdf"
        if not a.pdf:
            with urlopen(PDF, timeout=40) as r:
                path.write_bytes(r.read())
        save("culture_bounds.json", audit(path), a.write)
    save("replication_design.json", replication_design(), a.write)
    print("Verified native PDF markers, axes and admissible paired culture responses")

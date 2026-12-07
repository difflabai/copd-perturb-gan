"""Trace published AIRFLOW-3 cumulative first-exacerbation curves on two rasters."""

import argparse
import csv
import hashlib
import io
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from forecast import ROOT, save_or_check
from PIL import Image
from scipy.ndimage import median_filter
from scipy.optimize import isotonic_regression

# The endpoints are the centers of the ticks for day 0, day 400, risk 0 and risk 1.
AXES = {
    "severe": {"pdf": (154, 684.5, 385, 51.5), "web": (81, 362, 203, 27)},
    "moderate_or_severe": {
        "pdf": (154.5, 685.5, 393.5, 80.5),
        "web": (82, 364, 209, 42.5),
    },
}
DAYS = np.arange(366)


def trace(image, axes, channel):
    x0, x400, y0, y1 = axes
    rgb = np.asarray(image.convert("RGB"), dtype=int)
    # The center line is more saturated and darker than its confidence band.
    color = rgb[:, :, channel]
    strength = color - (rgb[:, :, 2 - channel] + rgb[:, :, 1]) / 2
    strength[(rgb.min(axis=2) > 167) | (color <= rgb[:, :, 2 - channel])] = 0
    days, risks = [0.0], [0.0]
    for x in range(int(x0) + 1, int(np.ceil(x0 + 370 * (x400 - x0) / 400))):
        column = strength[int(y1) : int(y0) + 1, x]
        peak = column.max()
        if peak < (40 if image.width < 1000 else 60):
            continue
        sy = int(y1) + np.median(np.where(column >= peak - 8)[0])
        days.append(400 * (x - x0) / (x400 - x0))
        risks.append((y0 - sy) / (y0 - y1))
    if days[-1] < 365 or max(np.diff(days)) > 25:
        raise ValueError(
            f"Missing curve at {axes} channel {channel}. Last day {days[-1]}, max gap {max(np.diff(days))}"
        )
    raw = np.interp(DAYS, days, risks)
    monotone = isotonic_regression(median_filter(raw, size=3, mode="nearest")).x
    return monotone, {
        "columns": len(days) - 1,
        "max_gap_days": round(max(np.diff(days)), 2),
    }


def read(cache):
    rows = []
    audit = {}
    pdf = cache / "airflow3.pdf"
    audit["pdf_sha256"] = hashlib.sha256(pdf.read_bytes()).hexdigest()
    with tempfile.TemporaryDirectory() as tmp:
        prefix = Path(tmp) / "panel"
        subprocess.run(
            ["pdfimages", "-f", "6", "-l", "7", "-j", str(pdf), str(prefix)], check=True
        )
        for endpoint, num, fig in [("severe", 1, 3), ("moderate_or_severe", 0, 2)]:
            data = (prefix.parent / f"panel-{num:03d}.jpg").read_bytes()
            web_file = cache / f"fig{fig}.jpg"
            audit[f"figure_{fig}_web_sha256"] = hashlib.sha256(
                web_file.read_bytes()
            ).hexdigest()
            for source, binary in [("pdf", data), ("web", web_file.read_bytes())]:
                img = Image.open(io.BytesIO(binary))
                ys = []
                for arm, c in [("sham", 0), ("denervation", 2)]:
                    curve, quality = trace(img, AXES[endpoint][source], c)
                    audit[f"{endpoint}_{source}_{arm}"] = quality
                    ys.append(curve)
                for day, s, t in zip(DAYS, *ys, strict=True):
                    rows.append([endpoint, source, day, f"{s:.7f}", f"{t:.7f}"])
    return rows, audit


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    rows, audit = read(args.cache)
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["endpoint", "raster", "day", "sham", "denervation"])
    w.writerows(rows)
    file = ROOT / "curves.csv"
    if args.write:
        file.write_text(out.getvalue())
    elif out.getvalue() != file.read_text():
        raise ValueError("Curve extraction changed")
    save_or_check(ROOT / "digitization.json", audit, args.write)

"""Extract first all-cause readmission/death and integrate event-free survival in COPD-HELP."""

import argparse
import hashlib
import subprocess
import tempfile
from pathlib import Path
from urllib.request import urlopen

import numpy as np
from PIL import Image
from scipy.optimize import isotonic_regression

from source import ARM, save

URL = "https://ndownloader.figshare.com/files/54604748"
SHA = "04cdf1e94c64cecf64e38b445691019d1e633c235685944582b480d7e7187210"
# Time, risk-set counts, cumulative censorings and cumulative first events under Figure 2.
TIMES = np.arange(0, 49, 4)
RISK = np.array(
    [
        [119, 99, 87, 81, 73, 70, 62, 56, 48, 45, 43, 37, 31],
        [119, 108, 93, 81, 69, 65, 57, 48, 46, 43, 37, 36, 29],
    ]
)
CENSOR = np.array(
    [[0, 1, 2, 2, 2, 2, 2, 3, 5, 6, 7, 8, 9], [0, 2, 3, 3, 5, 5, 5, 5, 6, 7, 9, 10, 15]]
)
EVENT = np.array(
    [
        [0, 19, 30, 36, 44, 47, 55, 60, 66, 68, 69, 74, 79],
        [0, 9, 23, 35, 45, 49, 57, 66, 67, 69, 73, 73, 75],
    ]
)


def image_from_pdf(data):
    assert hashlib.sha256(data).hexdigest() == SHA
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "study.pdf"
        path.write_bytes(data)
        base = Path(tmp) / "figure"
        subprocess.run(
            ["pdfimages", "-f", "20", "-l", "20", "-png", str(path), str(base)],
            check=True,
            capture_output=True,
        )
        a = np.array(Image.open(Path(tmp) / "figure-000.png").convert("RGB")).astype(
            int
        )
    assert a.shape == (828, 1380, 3)
    return a


def grouped(index):
    # Independent actuarial approximation, placing interval events at the midpoint.
    # Censoring inside each interval removes half a person-interval per censor.
    events = np.diff(EVENT[index])
    exposed = RISK[index, :-1] - np.diff(CENSOR[index]) / 2
    factors = 1 - events / exposed
    survival = np.r_[1.0, np.cumprod(factors)]
    g = events / (exposed * (exposed - events))
    return survival, g


def digitize(a, index, sensitivity=0):
    # Axis ticks in native 1380×828 raster: 0 and 48 weeks; 100% and 0%.
    x = np.arange(282, 1333)
    week = (x - 282) * 48 / 1050
    y = np.arange(80, 518)
    red, green, blue = np.moveaxis(a[80:518, 282:1333, :], 2, 0)
    if index == 0:
        eligible = (blue - red > 25 + sensitivity) & (blue - green > 3) & (red < 165)
    else:
        eligible = (red - green > 60 + sensitivity) & (red - blue > 40) & (green < 175)
    mid, _ = grouped(index)
    j = np.minimum(np.searchsorted(TIMES[1:], week, side="left"), len(TIMES) - 2)
    # Published risk table brackets plausible vertical positions in each interval
    # and excludes colored artifacts in annotation arrows, labels and HR inset.
    yy = (516 - y) / 430
    allowed = (yy[:, None] <= mid[j] + 0.016) & (yy[:, None] >= mid[j + 1] - 0.016)
    pixels = []
    for col in range(len(x)):
        hits = y[eligible[:, col] & allowed[:, col]]
        pixels.append(np.median(hits) if len(hits) else np.nan)
    pixels = np.array(pixels)
    found = np.flatnonzero(np.isfinite(pixels))
    assert len(found) > len(x) * 0.45 and np.diff(found).max() < 28
    pixels = np.interp(x, x[found], pixels[found])
    pixels[0] = 86
    curve = np.clip(isotonic_regression((516 - pixels) / 430, increasing=False).x, 0, 1)
    return week, curve


def areas(week, survival, h):
    visible = week < h
    return np.trapz(
        np.r_[survival[visible], np.interp(h, week, survival)], np.r_[week[visible], h]
    )


def statistics(h):
    n = h // 4
    areas_by_arm = []
    variances = []
    for index in (0, 1):
        s, g = grouped(index)
        areas_by_arm.append(np.sum((s[:n] + s[1 : n + 1]) * 2))
        # Post-jump integral after midpoint j includes half that interval and all
        # subsequent half-intervals. Greenwood covariance assumes independent arms.
        tail = np.array(
            [
                2 * s[j + 1] + sum(2 * (s[k] + s[k + 1]) for k in range(j + 1, n))
                for j in range(n)
            ]
        )
        variances.append(sum(g[:n] * tail**2))
    gain = (areas_by_arm[1] - areas_by_arm[0]) * 7
    se = np.sqrt(sum(variances)) * 7
    return gain, gain - 1.96 * se, gain + 1.96 * se


def outcomes(data):
    assert np.all(RISK + EVENT + CENSOR == 119)
    img = image_from_pdf(data)
    curves = [digitize(img, i)[1] for i in range(2)]
    alt = [digitize(img, i, 15)[1] for i in range(2)]
    week = np.linspace(0, 48, len(curves[0]))
    rows = []
    checks = []
    for j, w in enumerate(TIMES):
        p, m = (np.interp(w, week, c) for c in curves)
        rmst = (areas(week, curves[1], w) - areas(week, curves[0], w)) * 7
        check = (areas(week, alt[1], w) - areas(week, alt[0], w)) * 7
        est, lo, hi = statistics(w)
        rows.append(
            {
                "week": w,
                "placebo_event_free": p,
                "mepolizumab_event_free": m,
                "risk_difference_active_minus_placebo": p - m,
                "extra_event_free_days": rmst,
                "threshold_change_days": check - rmst,
                "grouped_extra_days": est,
                "grouped_ci_low": lo,
                "grouped_ci_high": hi,
            }
        )
        for i, arm in enumerate(ARM):
            checks.append(
                {
                    "week": w,
                    "arm": arm,
                    "at_risk": RISK[i, j],
                    "censored": CENSOR[i, j],
                    "first_events": EVENT[i, j],
                    "grouped_survival": grouped(i)[0][j],
                    "curve_survival": [p, m][i],
                }
            )
    return rows, checks


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pdf", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    if args.pdf:
        data = args.pdf.read_bytes()
    else:
        with urlopen(URL, timeout=45) as f:
            data = f.read()
    rows, checks = outcomes(data)
    save("discharge_survival.csv", rows, args.write)
    save("risk_table.csv", checks, args.write)

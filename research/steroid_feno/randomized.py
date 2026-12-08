"""Extract Su Table S3 and compare stratum-specific regimen effects with Wu Table 4."""

import argparse
import hashlib
import re
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from feno_data import HERE, table

SOURCES = {
    "su-supp.pdf": (
        "https://ars.els-cdn.com/content/image/1-s2.0-S0300289621003938-mmc1.pdf",
        "a12a78a2c025d681f27be60456ce7d02e1517d4f81e02530a49a9312522e847e",
    ),
    "medi-97-e11922-g004.jpg": (
        "https://pmc-oa-opendata.s3.amazonaws.com/PMC6392665.1/medi-97-e11922-g004.jpg",
        "840b3836a52c39647d3013cae99ff2d9a9a5b65eef4b620bb9043e561da4e724",
    ),
}
# Wu Table 4 is an image. Original order is high combination, high LAMA, low combination, low LAMA.
WU = {
    "FeNO": [
        (-25.80, -37.70, -13.90),
        (-4.45, -9.02, 0.12),
        (1.31, -1.38, 4.00),
        (0.50, -1.73, 2.73),
    ],
    "CAT": [
        (-7.20, -9.94, -4.46),
        (-2.90, -5.02, -0.78),
        (-1.72, -3.99, 0.55),
        (-2.03, -3.89, -0.17),
    ],
    "FEV1": [
        (0.23, 0.11, 0.35),
        (0.06, -0.02, 0.14),
        (0.12, 0.06, 0.18),
        (0.11, 0.05, 0.17),
    ],
}
ORDER = ["high_combination", "high_LAMA", "low_combination", "low_LAMA"]


def source(cache):
    cache.mkdir(exist_ok=True, parents=True)
    for file, (url, sha) in SOURCES.items():
        path = cache / file
        if not path.exists():
            response = requests.get(url, timeout=40)
            response.raise_for_status()
            content = response.content
            if hashlib.sha256(content).hexdigest() != sha:
                raise ValueError(f"Changed source: {file}")
            path.write_bytes(content)
        assert hashlib.sha256(path.read_bytes()).hexdigest() == sha
    pdf = subprocess.check_output(
        ["pdftotext", "-layout", str(cache / "su-supp.pdf"), "-"], text=True
    )
    return pdf.split("\fTable S3\n")[1].split("\fTable S4")[0]


def parse_line(section, key):
    lines = [r for r in section.splitlines() if r.lstrip().startswith(key)]
    assert len(lines) == 1
    pat = r"(-?\d+(?:\.\d+)?)\s*\(\s*(-?\d+(?:\.\d+)?),\s*(-?\d+(?:\.\d+)?)\)"
    raw = np.asarray(re.findall(pat, lines[0]), float)
    assert raw.shape == (4, 3)
    # Su lists low SFC, high SFC, low TIO, high TIO.
    return raw[[1, 3, 0, 2]]


def randomized(cache, write):
    page = source(cache)
    fe, tail = page.split("Changes of CAT form baseline")
    cat, lung = tail.split("Changes of lung function form baseline")
    arms = []
    results = []
    data = {("Wu", m, "endpoint"): np.array(a) for m, a in WU.items()}
    for m, section in [("FeNO", fe), ("CAT", cat)]:
        for k in (4, 12):
            data[("Su", m, f"week{k}")] = parse_line(section, f"Week {k}")
    data[("Su", "FEV1", "week12")] = parse_line(lung, "FEV1, ml") / 1000
    for (study, m, visit), raw in data.items():
        vals = raw[:, 0]
        for name, (v, lo, hi) in zip(ORDER, raw, strict=True):
            assert lo <= v <= hi
            arms.append(
                {
                    "study": study,
                    "outcome": m,
                    "visit": visit,
                    "arm": name,
                    "raw_change": v,
                    "source_lower": lo,
                    "source_upper": hi,
                }
            )
        sign = 1 if m == "FEV1" else -1
        for group, weight in [
            ("high", [1, -1, 0, 0]),
            ("low", [0, 0, 1, -1]),
            ("high_minus_low", [1, -1, -1, 1]),
        ]:
            c = sign * np.array(weight)
            val = c @ vals
            # Arm intervals are rounded, sometimes asymmetric. Approximate the
            # independent-arm margin by propagating the published widths.
            margin = np.linalg.norm(c * (raw[:, 2] - raw[:, 1]) / 2)
            bad = m == "FeNO" and study == "Su" and visit == "week12" and c[0] != 0
            results.append(
                {
                    "study": study,
                    "outcome": m,
                    "visit": visit,
                    "subgroup": group,
                    "benefit": val,
                    "lower_approx": val - margin if not bad else np.nan,
                    "upper_approx": val + margin if not bad else np.nan,
                    "source_interval_discrepancy": bad,
                }
            )
    a = pd.DataFrame(arms)
    r = pd.DataFrame(results)
    table(a, "randomized_arms.csv", write)
    table(r, "randomized_effects.csv", write)
    paired = []
    for m in WU:
        rows = r[(r.outcome == m) & (r.subgroup == "high_minus_low")]
        old = rows[rows.study == "Wu"].benefit.item()
        new = rows[(rows.study == "Su") & (rows.visit == "week12")].benefit.item()
        paired.append(
            {
                "outcome": m,
                "wu_forecast": old,
                "su_observed": new,
                "wu_error": abs(new - old),
                "zero_error": abs(new),
            }
        )
    np.testing.assert_allclose([x["wu_forecast"] for x in paired], [22.16, 4.61, 0.16])
    table(pd.DataFrame(paired), "interaction_transfer.csv", write)
    held = -a[
        (a.study == "Su")
        & (a.outcome == "CAT")
        & (a.visit == "week4")
        & (a.arm == "high_combination")
    ].raw_change.item()
    f = pd.read_csv(HERE / "su_profile_forecasts.csv")[["method", "cat_gain"]]
    f["trial_mean_cat_gain"] = held
    f["absolute_error"] = (f.cat_gain - held).abs()
    f["exceeds_profile_floor"] = f.cat_gain > 4
    table(f, "profile_trial_comparison.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    randomized(a.cache, a.write)

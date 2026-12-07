"""Check source-figure arithmetic independently and validate the external endpoints."""

import argparse
import csv
import json
import subprocess
import tempfile
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree as ET

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent


def audit(pdf):
    functional = list(csv.DictReader((ROOT / "functional.csv").open()))
    arm = lambda r: (r["exercise"], r["year"], r["outcome"], r["arm"])
    for key in {arm(r) for r in functional}:
        total, low, high = sorted(
            [r for r in functional if arm(r) == key],
            key=lambda r: ["all", "low", "high"].index(r["perfusion"]),
        )
        weighted = sum(
            float(r["bar_rate"]) * int(r["eligible"]) for r in (low, high)
        ) / int(total["eligible"])
        assert int(low["eligible"]) + int(high["eligible"]) == int(total["eligible"])
        assert abs(weighted - float(total["bar_rate"])) < 0.005
    metrics = json.loads((ROOT / "scores.json").read_text())
    y = np.concatenate(
        [
            np.r_[np.ones(k), np.zeros(n - k)]
            for k, n in zip(
                np.ravel(metrics["target_events"]),
                np.ravel(metrics["target_eligible"]),
                strict=True,
            )
        ]
    )
    for name, q in metrics["forecast"].items():
        prediction = np.repeat(np.ravel(q), np.ravel(metrics["target_eligible"]))
        assert abs(np.square(prediction - y).mean() - metrics["brier"][name]) < 1e-12

    rows = list(csv.DictReader((ROOT / "mortality_steps.csv").open()))
    table = json.loads((ROOT / "survival.json").read_text())

    def trace(panel, arm):
        pairs = [
            (float(r["year"]), float(r["cumulative_mortality"]))
            for r in rows
            if (r["panel"], r["arm"]) == (panel, arm)
        ]
        return np.asarray(pairs).T

    def at(curve, t):
        return curve[1, np.maximum(0, np.searchsorted(curve[0], t, side="right") - 1)]

    # Independent coordinates from 0 and 10 year ticks and the plotted 0/1 mortality ticks.
    axes = {
        "A1": (71.0, 189.94, 425.61, 334.03),
        "A2": (243.71, 362.66, 425.61, 334.03),
        "A3": (419.96, 538.9, 425.61, 334.03),
        "B1": (71.0, 189.94, 602.51, 510.92),
        "B2": (243.90, 362.85, 602.45, 510.86),
        "B3": (419.96, 538.9, 602.45, 510.86),
    }
    count = 0
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "page"
        subprocess.run(
            ["pdftoppm", "-f", "3", "-l", "3", "-r", "288", "-png", str(pdf), str(out)],
            check=True,
        )
        img = np.asarray(
            Image.open(next(Path(td).glob("*.png"))).convert("RGB"), dtype=float
        )
        for panel, (x0, x10, y0, y1) in axes.items():
            med, surg = [trace(panel, a) for a in ("medical", "surgery")]
            for horizon in (1, 3, 5, 7):
                grid = (np.arange(horizon * 3650) + 0.5) / 3650
                approx = 12 * horizon * (at(med, grid) - at(surg, grid)).mean()
                assert (
                    abs(
                        approx
                        - table[panel]["horizons"][str(horizon)][
                            "months_alive_difference"
                        ]
                    )
                    < 0.002
                )
            for t in np.arange(0.21, 6.98, 0.13):
                p, q = at(med, t), at(surg, t)
                if (
                    abs(p - q) < 0.025
                    or min(np.min(abs(curve[0] - t)) for curve in (med, surg)) < 0.035
                ):
                    continue
                x = round(4 * (x0 + t * (x10 - x0) / 10))
                for value, color in [(p, [124, 126, 128]), (q, [173, 175, 177])]:
                    ypx = round(4 * (y0 + (y1 - y0) * value))
                    band = img[ypx - 3 : ypx + 4, x - 1 : x + 2]
                    assert np.min(np.max(abs(band - color), axis=2)) < 24, (
                        panel,
                        t,
                        value,
                    )
                    count += 1
    print(
        f"Verified 48 pooled functional rates, all individual-equivalent Brier scores, 24 numerical integrals and {count} raster curve positions"
    )


def external():
    for pmid, terms in {
        "9314992": ["103 patients", "96 patients", "r = .38", "25% vs 34%"],
        "16304304": ["Fifty-three", "Six in-hospital deaths", "14.7", "9.8 to 19.7"],
        "10911005": ["24 to surgery", "50 m", "20 m"],
    }.items():
        url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id={pmid}&retmode=xml"
        with urlopen(url, timeout=30) as r:
            txt = " ".join(ET.parse(r).getroot().itertext())
        assert all(t in txt for t in terms), pmid
    with urlopen(
        "https://pmc-oa-opendata.s3.amazonaws.com/PMC10910650.1/PMC10910650.1.xml",
        timeout=30,
    ) as r:
        doc = ET.parse(r)
    table = doc.find(".//table-wrap[@id='T3']")
    rows = [" ".join("".join(c.itertext()) for c in tr) for tr in table.iter("tr")]
    assert "LVRS (n=118)" in rows[0]
    assert any("11 (5.5)" in row and "3 (1.8)" in row for row in rows)
    print(
        "Verified three independent clinical reports and the UK registry’s published counts"
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf", type=Path)
    p.add_argument("--external", action="store_true")
    args = p.parse_args()
    audit(args.pdf)
    if args.external:
        external()

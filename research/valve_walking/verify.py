"""Cross-check the input rows, figure marks, archived forecasts and decision quantities."""

import argparse
import re
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from scipy.stats import binomtest, energy_distance

from external import FILES
from source import HERE, UK_SHA, UK_URL, checked


def layout(pdf, page):
    return subprocess.check_output(
        ["pdftotext", "-layout", "-f", str(page), "-l", str(page), str(pdf), "-"],
        text=True,
    ).replace("–", "-")


def source_checks(pdf):
    patients = pd.read_csv(HERE / "patients.csv").set_index("patient")
    text = layout(pdf, 42)
    parsed = set()
    for match in re.finditer(
        r"(?m)^ *(\d+)[ bc]*\s+([LR][UL]L) +(No|NA|Yes) +([^\n]+)$", text
    ):
        patient, lobe, cv, tail = match.groups()
        row = patients.loc[int(patient)]
        assert row.lobe == lobe and cv == ("NA" if pd.isna(row.cv) else row.cv)
        values = [np.nan if token == "-" else float(token) for token in tail.split()]
        cols = [
            "atelectasis",
            "fev1_pct",
            "rv_l",
            "walk_m",
            "sgrq_change",
            "endurance_s",
        ]
        np.testing.assert_allclose(row[cols].astype(float), values, equal_nan=True)
        parsed.add(int(patient))
    assert parsed == set(patients.index)
    arm_summary = " ".join(layout(pdf, 41).split())
    assert re.search(r"6MWD: > 26-m improvement\d+ 12 \(52\) 4 \(17\)", arm_summary)
    markers = pd.read_csv(HERE / "figure_walk.csv")
    with tempfile.TemporaryDirectory() as tmp:
        raster = Path(tmp) / "page"
        subprocess.run(
            [
                "pdftoppm",
                "-r",
                "300",
                "-f",
                "38",
                "-l",
                "38",
                "-singlefile",
                "-png",
                str(pdf),
                str(raster),
            ],
            check=True,
        )
        pixels = np.asarray(Image.open(raster.with_suffix(".png")).convert("RGB"))
    for row in markers.itertuples():
        x, y = round(row.x * 300 / 72), round(row.y * 300 / 72)
        tile = pixels[y - 10 : y + 11, x - 10 : x + 11].astype(int)
        red, green, blue = tile.transpose(2, 0, 1)
        color = (
            tile.max(2) < 75
            if row.figure_cv == "positive"
            else (green - red > 20) & (green - blue > 10)
        )
        assert color.sum() > 95
    sham = markers.query("arm=='sham' and walk_rounded_m!=0")
    assert [sum(sham.walk_m >= cut) for cut in (24.5, 25.5)] == [5, 4]


def external_checks(folder):
    trial = " ".join(layout(folder / "transform.pdf", 17).split())
    assert "19/65 (29.2%)" in trial and "In 14 subjects" in trial
    fda = " ".join(layout(folder / "fda.pdf", 32).split())
    assert "34 (26.6%)" in fda and "four (4) early deaths (3.1%)" in fda
    obs = (
        pd.read_csv(HERE / "external.csv")
        .query("study=='TRANSFORM' and outcome=='walk_ge26'")
        .set_index("arm")
    )
    assert list(obs.loc["valve", ["count", "reported_n"]]) == [33, 63]
    assert list(obs.loc["control", ["count", "reported_n"]]) == [4, 31]
    treated, control = 33 / 63, 4 / 31
    l1, u1 = binomtest(33, 63).proportion_ci(method="wilson")
    l2, u2 = binomtest(4, 31).proportion_ci(method="wilson")
    ci = (
        treated - control - np.hypot(treated - l1, u2 - control),
        treated - control + np.hypot(u1 - treated, control - l2),
    )
    # Without paired harm flags, enumerate every admissible count for responders without pneumothorax.
    feasible = {
        r - h for r in range(33, 36) for h in range(20) if h <= r and 19 - h <= 65 - r
    }
    assert (min(feasible), max(feasible)) == (14, 35)
    print(
        f"Six-month response difference {(treated - control) * 100:.1f} points, Newcombe 95% interval {100 * ci[0]:.1f} to {100 * ci[1]:.1f}."
    )
    return (
        pd.read_csv(HERE / "transform_walk.csv").query("arm=='valve'").walk_m.to_numpy()
    )


def archive_checks(y):
    results = pd.read_csv(HERE / "distribution_scores.csv")
    forecasts = pd.read_csv(HERE / "spread_scores.csv")
    for arm in ["absent", "absent_walk"]:
        xs = []
        for seed in [22, 251]:
            with np.load(HERE / "weights" / f"{arm}-primary-{seed}.npz") as state:
                xs.append(
                    state["mean"][0]
                    + state["sd"][0] * state["draws_3000"][:, 0].astype(float)
                )
        x = np.concatenate(xs)
        res = results.query(
            "arm==@arm and method=='primary' and seed=='ensemble' and updates==3000 and not adjusted and study=='TRANSFORM'"
        ).iloc[0]
        # E|X-Y| - E|X-X'|/2 = (D_energy^2 + E|Y-Y'|)/2.
        alternate = (energy_distance(x, y) ** 2 + np.abs(y[:, None] - y).mean()) / 2
        np.testing.assert_allclose(alternate, res.mean_crps_m, atol=1e-7)
        probs = forecasts.query(
            "arm==@arm and method=='primary' and seed=='ensemble' and updates==3000 and not adjusted and study=='LIBERATE'"
        ).set_index("outcome")
        for threshold in (25, 54):
            np.testing.assert_allclose(
                np.count_nonzero(x >= threshold) / len(x),
                probs.loc[f"walk_ge{threshold}", "forecast"],
                atol=1e-9,
            )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    folder = p.parse_args().folder
    checked(folder / "nihr.pdf", UK_URL, UK_SHA)
    for name in ["transform.pdf", "fda.pdf"]:
        checked(folder / name, *FILES[name])
    source_checks(folder / "nihr.pdf")
    archive_checks(external_checks(folder))
    print(
        "Verified UK inputs, trial counts, external distribution scores and both one-year thresholds."
    )

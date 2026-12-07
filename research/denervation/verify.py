"""Independent checks on time, risks, the grouped variance and joint bounds."""

import csv
import itertools
import json

import numpy as np
from forecast import ROOT
from scipy.integrate import simpson
from uncertainty import variance_range


def curve_checks(r):
    with (ROOT / "curves.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    # Direct visual readings at day 365 from the calibrated ticks in figures 2A and 3A.
    endpoints = {"severe": [0.137, 0.210], "moderate_or_severe": [0.713, 0.758]}
    for key, expected in endpoints.items():
        differences = []
        for source in ("pdf", "web"):
            selected = [
                z for z in rows if z["endpoint"] == key and z["raster"] == source
            ]
            y = np.array(
                [[float(z["sham"]), float(z["denervation"])] for z in selected]
            )
            assert np.max(abs(y[-1] - expected)) < 0.005
            curve_diff = y[:, 0] - y[:, 1]
            days = simpson(curve_diff, x=np.arange(len(y)))
            published = r["timing"][key + "_" + source]["365"]["days_difference"]
            assert abs(days - published) < 0.2
            differences.append(days)
        assert abs(differences[0] - differences[1]) < 0.6
    # Exact restricted mean variance on a step function with ties and censoring.
    times = np.array([22.2, 22.8, 95.75, 100.4, 128.3, 168.6, 244.2, 293.3])
    at_risk = np.array([187, 175, 165, 159, 140, 126, 108, 96])
    deaths = np.array([2, 1, 3, 2, 3, 1, 2, 1])
    survival = np.r_[1.0, np.cumprod(1 - deaths / at_risk)]
    durations = np.diff(np.r_[times, 300])
    remaining = np.cumsum((survival[1:] * durations)[::-1])[::-1]
    exact = np.sum(remaining**2 * deaths / (at_risk * (at_risk - deaths)))
    grid = survival[np.searchsorted(times, np.arange(301), side="right")]
    lo, hi = variance_range(grid, [198, 160, 115, 90])
    assert lo < exact < hi


def joint_checks(r):
    trial = json.loads((ROOT / "trial_data.json").read_text())
    for arm in ("sham", "denervation"):
        early, n = trial["safety"]["early"]["All events"][arm]
        later, _ = trial["later_sae"][arm]
        year, _ = trial["safety"]["year"]["All events"][arm]
        matches = [b for b in range(min(early, later) + 1) if early + later - b == year]
        assert matches == [r["sae_window_counts"][arm]["both"]]
        improved, assessed = trial["tdi"][arm]
        possible = []
        for n_positive in range(improved, improved + n - assessed + 1):
            for overlap in range(min(n_positive, early) + 1):
                if n_positive + early - overlap <= n:
                    possible.append((n_positive - overlap) / n)
        assert [min(possible), max(possible)] == r[
            "tdi_response_without_early_sae_bounds"
        ][arm]
    # Interpret the joint benefit bounds as marginal contrasts over all randomized.
    values = [
        a - b
        for a, b in itertools.product(
            *[
                r["tdi_response_without_early_sae_bounds"][arm]
                for arm in ("denervation", "sham")
            ]
        )
    ]
    assert [min(values), max(values)] == r[
        "tdi_response_without_early_sae_difference_bounds"
    ]


if __name__ == "__main__":
    results = json.loads((ROOT / "results.json").read_text())
    curve_checks(results)
    joint_checks(results)
    print(
        "Verified both curve extractions, integrated differences, grouped variance and joint outcome bounds."
    )

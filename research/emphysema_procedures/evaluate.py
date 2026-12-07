"""Evaluate measured response, loss to follow-up and calibrated probabilities."""

import argparse
import csv
import json
from math import sqrt
from statistics import NormalDist

import numpy as np
from scipy.optimize import linprog
from scipy.stats import spearmanr
from sources import ROOT, save


def wilson(y, n):
    z = NormalDist().inv_cdf(0.975)
    p = y / n
    base = 1 + z * z / n
    center = (p + z * z / (2 * n)) / base
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / base
    return center - half, center + half


def rd(y1, n1, y0, n0):
    p, q = y1 / n1, y0 / n0
    a, b = wilson(y1, n1)
    c, d = wilson(y0, n0)
    return {
        "difference": p - q,
        "ci": [p - q - np.hypot(p - a, d - q), p - q + np.hypot(b - p, q - c)],
    }


def brier(p, r):
    return r * (1 - p) ** 2 + (1 - r) * p**2


def personal_bounds(a, b):
    # Extremize the probability of a >=2-point benefit over couplings of these two marginals.
    u, m = np.unique(a, return_counts=True)
    v, n = np.unique(b, return_counts=True)
    costs = (v[None, :] - u[:, None] >= 2).astype(float).ravel()
    equality = np.vstack(
        [np.kron(np.eye(len(u)), np.ones(len(v))), np.tile(np.eye(len(v)), len(u))]
    )
    rhs = np.r_[m / sum(m), n / sum(n)]

    def optimize(sign):
        res = linprog(
            sign * costs, A_eq=equality, b_eq=rhs, bounds=(0, None), method="highs"
        )
        if not res.success:
            raise ValueError(res.message)
        return sign * res.fun

    return [optimize(1), optimize(-1)]


def score():
    bars = json.loads((ROOT / "celeb_bars.json").read_text())
    f = json.loads((ROOT / "forecasts.json").read_text())
    clinical = json.loads((ROOT / "trial_tables.json").read_text())
    s, v = [np.array(bars["cat"][arm]["changes"]) for arm in clinical["arms"]]
    y1, y0 = int(sum(s <= -2)), int(sum(v <= -2))
    n1, n0 = clinical["randomized"]
    d1, d0 = np.add(
        clinical["died_before_procedure"], clinical["died_after_procedure"]
    ).tolist()
    limits = [[y1, y1 + n1 - len(s) - d1], [y0, y0 + n0 - len(v) - d0]]
    marked = bars["cat"]["valves"]["marked"]
    repeats_min = clinical["repeat_procedure_main_text"][1]
    # At least one crossover is explicitly included among the seven rebronchoscopies.
    repeats_max = repeats_min + clinical["crossovers"][1] - 1
    result = {
        "cat": {
            "observed": rd(y1, len(s), y0, len(v)),
            "documented_per_randomized": rd(y1, n1, y0, n0),
            "alive_and_improved_possible_counts": limits,
            "missingness_rd_bounds": [
                limits[0][0] / n1 - limits[1][1] / n0,
                limits[0][1] / n1 - limits[1][0] / n0,
            ],
            "hl_valve_minus_surgery": np.median(v[None, :] - s[:, None]),
            "independent_pair_at_least_two_better_with_surgery": np.mean(
                v[None, :] - s[:, None] >= 2
            ),
            "individual_coupling_bounds_if_marginals_apply": personal_bounds(s, v),
            "documented_improvement_without_additional_procedure_counts": {
                "surgery": [max(0, y1 - clinical["repeat_procedure_main_text"][0]), y1],
                "valves": [
                    max(0, y0 - repeats_max + sum(x > -2 for x in marked)),
                    y0 - sum(x <= -2 for x in marked),
                ],
            },
            "repeat_or_crossover_valves_possible": [repeats_min, repeats_max],
        }
    }
    scores = {}
    for endpoint, threshold in [("cat", -2), ("dyspnoea", -1)]:
        arr = bars[endpoint]["valves"]["changes"]
        y = sum(c <= threshold for c in arr)
        n = len(arr)
        missing = n0 - n - d0
        observed_rate = y / n
        scores[endpoint] = {}
        for method, p in f[endpoint].items():
            projected = [brier(p, y / n0), brier(p, (y + missing) / n0)]
            line = {
                "p": p,
                "plotted_n": n,
                "improved": y,
                "brier_assessed": brier(p, observed_rate),
                "all_randomized_possible_brier": sorted(projected),
            }
            if endpoint == "dyspnoea":
                line["table36_brier_range"] = sorted(
                    [brier(p, y / 36), brier(p, (y + 1) / 36)]
                )
            scores[endpoint][method] = line
    a = f["cat"]["primary"]
    b = f["cat"]["one-year IMPACT"]
    r = wilson(y0, len(v))
    result["cat"]["primary_minus_time_matched_brier_ci"] = sorted(
        brier(a, q) - brier(b, q) for q in r
    )
    result["celeb_scores"] = scores
    with (ROOT / "valve_patients.csv").open() as stream:
        records = list(csv.DictReader(stream))
    early = {}
    for group in ["all_measured", "not_positive", "known_negative"]:
        rows = [
            r
            for r in records
            if r["footnote"] != "c"
            and (
                group == "all_measured"
                or (
                    r["collateral_ventilation"] != "Yes"
                    if group == "not_positive"
                    else r["collateral_ventilation"] == "No"
                )
            )
        ]
        fev, health, walk = np.array(
            [
                [
                    float(r[k])
                    for k in ("fev1_relative_percent", "sgrqc_points", "walk_m")
                ]
                for r in rows
            ]
        ).T
        indices = fev >= 15
        h = health <= -4
        w = walk >= 25
        early[group] = {
            "n": len(rows),
            "health": int(sum(h)),
            "walk": int(sum(w)),
            "both": int(sum(h & w)),
            "fev_responders": [
                int(sum(indices)),
                int(sum(indices & h)),
                int(sum(indices & w)),
            ],
            "fev_nonresponders": [
                int(sum(~indices)),
                int(sum(~indices & h)),
                int(sum(~indices & w)),
            ],
            "spearman_airflow_health": spearmanr(fev, -health).statistic,
        }
    result["believer_hifi"] = early
    observed = clinical["liberate_valve_response"]
    external = {}
    for method, est in f["paired"].items():
        scores = {k: brier(est[k], r) for k, r in observed.items()}
        external[method] = {
            "brier": scores,
            "mean_brier": np.mean(list(scores.values())),
            "predicted_health_and_walk": est["health4_walk25"],
        }
    result["liberate"] = external
    result["liberate_possible_health_and_walk_from_margins"] = [
        max(0, sum(observed.values()) - 1),
        min(observed.values()),
    ]
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    save("results.json", score(), p.parse_args().write)

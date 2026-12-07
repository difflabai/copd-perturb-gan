"""Quantify symptom-score agreement, missing-pair bounds and trial event contrasts."""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.stats import binomtest
from sklearn.metrics import roc_auc_score

ROOT = Path(__file__).resolve().parent


def proportion(k, n):
    ci = binomtest(int(k), int(n)).proportion_ci(method="wilson")
    return {
        "events": int(k),
        "n": int(n),
        "rate": float(k / n),
        "wilson95": [ci.low, ci.high],
    }


def screen(score_response, cough_response):
    a, b, c, d = [
        int(((score_response == v) & (cough_response == w)).sum())
        for v, w in [(1, 1), (1, 0), (0, 1), (0, 0)]
    ]
    return {
        "both": a,
        "score_only": b,
        "cough_only": c,
        "neither": d,
        "cough_among_score_negative": proportion(c, c + d),
        "cough_among_score_positive": proportion(a, a + b),
        "sensitivity": proportion(a, a + c),
        "specificity": proportion(d, b + d),
    }


def clinical_risk(events_a, n_a, events_c, n_c):
    a = proportion(events_a, n_a)
    c = proportion(events_c, n_c)
    p, q = a["rate"], c["rate"]
    lo = p - q - np.hypot(p - a["wilson95"][0], c["wilson95"][1] - q)
    hi = p - q + np.hypot(a["wilson95"][1] - p, q - c["wilson95"][0])
    return {"device": a, "control": c, "difference": p - q, "newcombe95": [lo, hi]}


def evaluate():
    cat = np.genfromtxt(ROOT / "changes.csv", delimiter=",", names=True)
    vas = np.genfromtxt(ROOT / "vas.csv", delimiter=",", names=True)
    y = cat["lcq_change"]
    x = cat["cat_change"]
    table = screen(x <= -2, y >= 1.3)
    missed = table["cough_among_score_negative"]
    missing = {}
    for n in [103, 122]:
        q = n - len(cat)
        missing[str(n)] = [
            missed["events"] / (missed["n"] + q),
            (missed["events"] + q) / (missed["n"] + q),
        ]
    # VAS was recorded in mm. Permit digitization error around integer boundaries.
    vas_values = vas["vas_change"]
    vas_tables = {}
    for threshold in [20, 30]:
        vas_tables[str(threshold)] = {
            str(t): screen(vas_values <= -threshold + t, vas["lcq_change"] >= 1.3)
            for t in [-0.1, 0, 0.1]
        }
    return {
        "cat": table,
        "leave_one_out_pearson_range": [
            float(
                f(
                    [
                        np.corrcoef(np.delete(x, i), np.delete(y, i))[0, 1]
                        for i in range(len(x))
                    ]
                )
            )
            for f in (min, max)
        ],
        "cat_cutoffs": {str(t): screen(x <= -t, y >= 1.3) for t in (1, 2, 3)},
        "lcq_cutoffs": {
            str(t): screen(x <= -2, y >= t) for t in (1.20, 1.25, 1.30, 1.35, 1.40)
        },
        "missing_bounds_cough_among_cat_negative": missing,
        "vas_20_30_and_digitizing_tolerance": vas_tables,
        "vas_auc_for_lcq": float(roc_auc_score(vas["lcq_change"] >= 1.3, -vas_values)),
        "cat_auc_for_lcq": float(roc_auc_score(y >= 1.3, -x)),
        "uk_reported_exacerbation": clinical_risk(18, 55, 26, 48),
        "uk_all_randomized_bounds_risk_difference": [
            (18 - 26 - 13) / 61,
            (18 + 6 - 26) / 61,
        ],
        "us_flute_exacerbation": clinical_risk(6, 33, 14, 36),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    path = ROOT / "monitoring.json"
    t = json.dumps(evaluate(), indent=2, allow_nan=False) + "\n"
    if args.write:
        path.write_text(t)
    else:
        assert path.read_text() == t

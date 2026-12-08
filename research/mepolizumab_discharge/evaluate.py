"""Score the forecasts locked before evaluation in MATINEE and extract discharge outcomes."""

import argparse
import re
from collections import defaultdict
from pathlib import Path

import numpy as np

from source import ARM, WEEKS, curve, read, registry, save


def evaluate(target):
    observed = {(r["arm"], r["week"]): r["risk"] for r in target}
    predictions = read("locked_forecasts.csv")
    detail = []
    groups = defaultdict(list)
    for row in predictions:
        week = int(row["week"])
        p, m = (observed[arm, week] for arm in ARM)
        p_hat, m_hat = (float(row[arm]) for arm in ARM)
        ratio = float(row["active_over_placebo_cumhaz"])
        anchored = -np.expm1(np.log1p(-p) * ratio)
        ids = {k: row[k] for k in ("method", "updates", "seed", "repeat")}
        detail.append(
            dict(
                **ids,
                week=week,
                placebo=p,
                active=m,
                forecast_placebo=p_hat,
                forecast_active=m_hat,
                anchored_active=anchored,
            )
        )
        groups[tuple(ids.values())].append(
            (p_hat - p, m_hat - m, (p_hat - m_hat) - (p - m), anchored - m)
        )
    scores = []
    for (method, step, seed, repeat), errors in groups.items():
        assert len(errors) == len(WEEKS)
        p, a, d, anch = np.mean(np.abs(errors), axis=0) * 100
        scores.append(
            {
                "method": method,
                "updates": step,
                "seed": seed,
                "repeat": repeat,
                "two_arm_mae_pp": (p + a) / 2,
                "placebo_mae_pp": p,
                "active_mae_pp": a,
                "benefit_mae_pp": d,
                "placebo_anchored_benefit_mae_pp": anch,
            }
        )
    return detail, scores


def longitudinal(results):
    names = (
        "eMRC",
        "SGRQ",
        "CAT",
        "WEMWBS",
        "LCADL",
        "SPPB",
        "handgrip",
        "sputum_eosinophils",
        "blood_eosinophils",
    )
    rows = []
    measures = results["outcomeMeasuresModule"]["outcomeMeasures"]
    for outcome, measure in zip(names, measures[11:20], strict=True):
        groups = {r["id"]: r["title"].lower() for r in measure["groups"]}
        assert set(groups.values()) == set(ARM)
        for visit in measure["classes"]:
            week = (
                int(re.search(r"\d+", visit["title"])[0])
                if visit["title"].lower() != "baseline"
                else 0
            )
            counts = {
                r["groupId"]: int(r["value"]) for r in visit["denoms"][0]["counts"]
            }
            for m in visit["categories"][0]["measurements"]:
                rows.append(
                    {
                        "outcome": outcome,
                        "week": week,
                        "arm": groups[m["groupId"]],
                        "n": counts[m["groupId"]],
                        "estimate": m["value"],
                        "statistic": measure["paramType"],
                        "registry_units": measure["unitOfMeasure"],
                        "dispersion": measure["dispersionType"],
                        "spread": m.get("spread", ""),
                        "low": m.get("lowerLimit", ""),
                        "high": m.get("upperLimit", ""),
                    }
                )
    assert len(rows) == 9 * 7 * 2
    return rows


def missing_cat(rows, results):
    measures = results["outcomeMeasuresModule"]["outcomeMeasures"]
    death_measure = measures[9]
    names = {g["id"]: g["title"].lower() for g in death_measure["groups"]}
    deaths = {
        names[m["groupId"]]: int(m["value"])
        for m in death_measure["classes"][0]["categories"][0]["measurements"]
    }
    bounds = []
    for arm in ARM:
        (row,) = [
            r
            for r in rows
            if r["arm"] == arm and r["outcome"] == "CAT" and r["week"] == 48
        ]
        n, mean = row["n"], float(row["estimate"])
        alive = 119 - deaths[arm]
        miss = alive - n
        bounds.append(
            {
                "arm": arm,
                "randomized": 119,
                "known_deaths": deaths[arm],
                "possible_survivors": alive,
                "observed": n,
                "missing_if_alive": miss,
                "mean": mean,
                "lowest": n * mean / alive,
                "highest": (n * mean + miss * 40) / alive,
                "missing_fraction": miss / alive,
            }
        )
    p, m = bounds
    return bounds, [
        {
            "min_difference": m["lowest"] - p["highest"],
            "max_difference": m["highest"] - p["lowest"],
            "symmetric_shift": (p["mean"] - m["mean"])
            / (p["missing_fraction"] + m["missing_fraction"]),
        }
    ]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    target = curve("matinee", args.cache)
    detail, scores = evaluate(target)
    results = registry("help", args.cache)
    rows = longitudinal(results)
    bounds, tipping = missing_cat(rows, results)
    for name, data in [
        ("matinee_curve", target),
        ("evaluation", detail),
        ("scores", scores),
        ("discharge_outcomes", rows),
        ("cat_bounds", bounds),
        ("cat_contrast", tipping),
    ]:
        save(name + ".csv", data, args.write)

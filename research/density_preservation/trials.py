"""Recover structural and functional randomized outcomes and freeze the SPARTA benchmark."""

import argparse
import json
import math
from pathlib import Path
from urllib.request import urlopen

import numpy as np
from prediction import ROOT, save
from scipy.stats import t


def study(n, cache):
    if cache:
        return json.loads((cache / (n + ".json")).read_text())
    with urlopen(
        "https://clinicaltrials.gov/api/v2/studies/" + n, timeout=30
    ) as response:
        return json.load(response)


def outcomes(d):
    return d["resultsSection"]["outcomeMeasuresModule"]["outcomeMeasures"]


def cells(m, n=0):
    c = m["classes"][n]
    return [float(v["value"]) for v in c["categories"][0]["measurements"]]


def spread(m, n=0):
    return [
        float(v["spread"]) for v in m["classes"][n]["categories"][0]["measurements"]
    ]


def arm_n(m):
    return [int(v["value"]) for v in m["denoms"][0]["counts"]]


def scan_slopes(m):
    rows = {}
    for c, a in zip(m["classes"], m["analyses"], strict=True):
        vals = [float(v["value"]) for v in c["categories"][0]["measurements"]]
        delta = float(a["paramValue"])
        assert abs(vals[0] - vals[1] - delta) < 0.015
        rows[c["title"]] = {
            "arms": vals,
            "difference": delta,
            "ci": [float(a["ciLowerLimit"]), float(a["ciUpperLimit"])],
        }
    return rows


def clinical(cache):
    trial = study("NCT00261833", cache)
    rapid = outcomes(trial)
    ole = outcomes(study("NCT00670007", cache))
    exact = outcomes(study("NCT00263887", cache))[0]
    assert (
        "Zemaira" in rapid[0]["groups"][0]["title"]
        and "Early Start" in ole[0]["groups"][0]["title"]
    )
    assert (
        exact["classes"][2]["title"] == "Change from Baseline"
        and exact["dispersionType"] == "Standard Deviation"
    )
    counts = np.array(arm_n(exact))
    means = cells(exact, 2)
    v = np.array(spread(exact, 2)) ** 2 / counts
    half = t.ppf(0.975, sum(v) ** 2 / sum(v**2 / (counts - 1))) * np.sqrt(sum(v))
    diff = means[0] - means[1]
    res = {
        "RAPID": {"density": scan_slopes(rapid[0]), "analyzed": arm_n(rapid[0])},
        "RAPID_OLE": {"density": scan_slopes(ole[0]), "analyzed": arm_n(ole[0])},
        "EXACTLE": {
            "n": counts.tolist(),
            "change": means,
            "unadjusted_difference": diff,
            "unadjusted_ci": [diff - half, diff + half],
        },
    }
    for i, key in [(2, "FEV1_percent_change"), (5, "shuttle_walk_m"), (6, "SGRQ")]:
        m = rapid[i]
        assert m["dispersionType"] == "Standard Error"
        values = cells(m)
        se = math.hypot(*spread(m))
        d = values[0] - values[1]
        res["RAPID"][key] = {
            "arm_means": values,
            "n": arm_n(m),
            "difference": d,
            "approx_se_independent_arms_ci": [d - 1.96 * se, d + 1.96 * se],
        }
    res["RAPID"]["exacerbations_per_year"] = cells(rapid[1])
    res["RAPID"]["serious_events"] = [
        [g["seriousNumAffected"], g["seriousNumAtRisk"]]
        for g in trial["resultsSection"]["adverseEventsModule"]["eventGroups"]
    ]
    return res


def prospective(results):
    # Each early participant appears in three training folds. Folds and seeds
    # average predictions, not independent evidence about a treatment effect.
    gaps = []
    for f in range(4):
        for seed in (22, 251):
            with np.load(
                ROOT / "weights" / f"primary-{seed}-{f}.npz", allow_pickle=False
            ) as z:
                placebo, active = z["slope_3000"]
                gaps.append(float(active - placebo))
    return {
        "study": "NCT01983241",
        "target": "3-year whole-lung PD15 change: randomized 60 mg/kg minus placebo, positive favors active",
        "primary_gan_g_per_l": 3 * np.mean(gaps),
        "trial_TLC_rate_benchmark_g_per_l": 3
        * results["RAPID"]["density"]["TLC"]["difference"],
        "trial_combined_rate_sensitivity_g_per_l": 3
        * results["RAPID"]["density"]["TLC + FRC combined"]["difference"],
        "no_benefit_g_per_l": 0.0,
        "comparison": "Compare absolute errors in the reported randomized difference at week 156. Use an annual slope times three only if the study reports annual slopes for the three-year period. Document scan volume, analysis population and adjustment before comparison.",
        "higher_dose": "The development trial assigned 0 or 60 mg/kg weekly. Independent incremental benefit of 120 versus 60 requires the randomized contrast. No GAN dose extrapolation is justified.",
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    result = clinical(a.cache)
    save("trials.json", result, a.write)
    save("prospective.json", prospective(result), a.write)
    print(
        "Verified clinical CT endpoints, independent randomized trial, function and frozen forecast"
    )

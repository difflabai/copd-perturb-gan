"""Compare external curve risks, days before first exacerbation and safety outcomes."""

import argparse
import csv
import json

import numpy as np
from forecast import ARMS, ROOT, forecast, save_or_check, standardize
from scipy.integrate import trapezoid
from statsmodels.stats.proportion import confint_proportions_2indep
from uncertainty import grouped_uncertainty


def contrast(groups):
    (e0, n0), (e1, n1) = (groups[a] for a in ARMS)
    ci = confint_proportions_2indep(e1, n1, e0, n0, method="newcomb", compare="diff")
    return {"counts": groups, "difference": e1 / n1 - e0 / n0, "ci95": list(ci)}


def calculate():
    observed = json.loads((ROOT / "trial_data.json").read_text())
    prior = observed["prior_fraction"]
    with (ROOT / "curves.csv").open() as stream:
        observations = list(csv.DictReader(stream))
    timing = {}
    extracts = {}
    uncertainty = {}
    for endpoint in ["severe", "moderate_or_severe"]:
        for raster in ["pdf", "web"]:
            rows = [
                r
                for r in observations
                if r["endpoint"] == endpoint and r["raster"] == raster
            ]
            assert [int(r["day"]) for r in rows] == list(range(366))
            curves = np.array([[float(r[a]) for a in ARMS] for r in rows])
            assert (np.diff(curves, axis=0) >= 0).all() and np.allclose(curves[0], 0)
            key = endpoint + "_" + raster
            extracts[key] = curves
            uncertainty[key] = grouped_uncertainty(curves, endpoint)
            timing[key] = {}
            for day in [30, 90, 180, 365]:
                time = trapezoid(1 - curves[: day + 1], axis=0)
                timing[key][str(day)] = {
                    "risks": curves[day].tolist(),
                    "risk_difference": float(np.diff(curves[day])[0]),
                    "restricted_days": time.tolist(),
                    "days_difference": float(np.diff(time)[0]),
                }
    target = extracts["severe_pdf"][-1]
    scores = {}
    for name, probs in forecast()["rates"].items():
        est = standardize(probs, prior)
        diff = float(np.diff(est)[0])
        scores[name] = {
            "standardized_risks": est.tolist(),
            "difference": diff,
            "arm_mean_absolute_error": float(np.abs(est - target).mean()),
            "difference_error": abs(diff - float(np.diff(target)[0])),
            "effect_at_prior_fractions_0_to_1": [
                round(float(np.diff(standardize(probs, f))[0]), 8)
                for f in np.linspace(0, 1, 101)
            ],
        }
    primary = scores["primary"]
    baseline_names = ["source_strata", "source_overall", "same_as_sham"]
    advance = (
        primary["difference"] * float(np.diff(target)[0]) > 0
        and primary["difference_error"] <= 0.05
        and all(
            primary["difference_error"] < scores[b]["difference_error"]
            for b in baseline_names
        )
    )
    safety = observed["safety"]
    safety_stats = {
        w: {k: contrast(g) for k, g in events.items()} for w, events in safety.items()
    }
    sae_categories = {}
    tdi_bounds = {}
    for arm in ARMS:
        early, total = safety["early"]["All events"][arm]
        year, n = safety["year"]["All events"][arm]
        late, nlate = observed["later_sae"][arm]
        deaths, _ = safety["early"]["All-cause mortality"][arm]
        assert n == total and nlate == n - deaths
        both = early + late - year
        assert 0 <= both <= min(early, late)
        sae_categories[arm] = {
            "early_only": early - both,
            "both": both,
            "later_only": late - both,
            "neither": n - year,
        }
        improved, assessed = observed["tdi"][arm]
        tdi_bounds[arm] = [
            max(0, improved - early) / n,
            min(n - early, improved + n - assessed) / n,
        ]
    tdi_joint = [
        tdi_bounds["denervation"][0] - tdi_bounds["sham"][1],
        tdi_bounds["denervation"][1] - tdi_bounds["sham"][0],
    ]
    later_first = {
        arm: [v["later_only"], sum(v.values())] for arm, v in sae_categories.items()
    }
    target_safe = safety_stats["early"]["All events"]["difference"] <= 0.03

    def arm_difference(arms):
        return arms["denervation"] - arms["sham"]

    follow_up = {
        "nct": "NCT07051707",
        "six_month_postbronchodilator_fev1_ml": {
            "no_effect": 0,
            "pilot_change_contrast": arm_difference(observed["pilot_fev1_ml"]["6 mo"]),
        },
        "twelve_month_postbronchodilator_fev1_ml": {
            "no_effect": 0,
            "pilot_change_contrast": arm_difference(observed["pilot_fev1_ml"]["12 mo"]),
            "pivotal_change_contrast": 1000
            * arm_difference(observed["pivotal_fev1_l"]),
        },
        "twelve_month_tdi_response_difference": {
            "no_effect": 0,
            "pivotal_assessed": contrast(observed["tdi"])["difference"],
        },
    }
    return {
        "airflow4_benchmarks": follow_up,
        "prior_fraction": prior,
        "scores": scores,
        "advance": bool(advance),
        "timing": timing,
        "grouped_uncertainty": uncertainty,
        "clinical_thresholds_met": {
            "five_point_hospitalization_reduction": bool(np.diff(target)[0] <= -0.05),
            "three_point_maximum_early_sae_excess": bool(target_safe),
        },
        "safety": safety_stats,
        "sae_window_counts": sae_categories,
        "new_sae_after_90_days_over_all_randomized": contrast(later_first),
        "tdi_complete_cases": contrast(observed["tdi"]),
        "tdi_response_without_early_sae_bounds": tdi_bounds,
        "tdi_response_without_early_sae_difference_bounds": tdi_joint,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    save_or_check(ROOT / "results.json", calculate(), args.write)

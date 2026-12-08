"""Compare the archived forecasts with the independent 12-week COPD trial."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

from registry import (
    CASA,
    ENDPOINTS,
    HERE,
    SGRQ,
    SOURCE,
    TARGET,
    measures,
    observations,
    results,
    table,
    week12,
)


def intervals(items):
    rows = []
    for idx in (5, 4, 7, 0):
        m = items[idx]
        for a in m["analyses"]:
            label = a.get("groupDescription", "").lower()
            if idx == 5:
                ep = ("cough" if "cough" in label else "sputum") + (
                    "_symptoms" if "symptom" in label else "_impact"
                )
            elif idx == 4:
                ep = next(s for s in SGRQ if s.split("_")[1] in label)
            else:
                ep = "fev1_ml" if idx == 7 else "fibrinogen"
            scale = 1000 if idx == 7 else 1
            assert float(a["ciPctValue"]) == 80 and a["ciNumSides"] == "TWO_SIDED"
            rows.append(
                {
                    "endpoint": ep,
                    "registered_effect": scale * float(a["paramValue"]),
                    "ci_level": 80,
                    "ci_lower": scale * float(a["ciLowerLimit"]),
                    "ci_upper": scale * float(a["ciUpperLimit"]),
                }
            )
    df = pd.DataFrame(rows)
    assert set(df.endpoint) == set(ENDPOINTS + ["fibrinogen"]) and df.endpoint.is_unique
    return df


def wilson(count, n):
    p = count / n
    z = norm.ppf(0.975)
    mid = p + z * z / (2 * n)
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (mid - half) / (1 + z * z / n), (mid + half) / (1 + z * z / n)


def difference(name, trial, active, n_active, control, n_control):
    p, q = active / n_active, control / n_control
    pl, pu = wilson(active, n_active)
    ql, qu = wilson(control, n_control)
    delta = p - q
    return {
        "trial": trial,
        "outcome": name,
        "active_events": active,
        "active_n": n_active,
        "placebo_events": control,
        "placebo_n": n_control,
        "difference_pp": 100 * delta,
        "ci95_low_pp": 100 * (delta - np.hypot(p - pl, qu - q)),
        "ci95_high_pp": 100 * (delta + np.hypot(pu - p, q - ql)),
    }


def score(cache, write):
    target = results(TARGET, cache)
    items = measures(target)
    obs = week12(target, TARGET)
    ci = intervals(items)
    check = obs.merge(ci, on="endpoint", validate="one_to_one")
    assert len(check) == 9
    # Both means and the independently reported contrasts are rounded in the registry.
    assert (
        abs(
            check.query("endpoint!='fev1_ml'").effect
            - check.query("endpoint!='fev1_ml'").registered_effect
        )
        <= 0.011
    ).all()
    # The target reports both arm means and the direct FEV1 contrast to 0.1 L.
    # For an identical unrounded contrast, both displays can hold over 0–50 mL.
    fev = check.set_index("endpoint").loc["fev1_ml"]
    assert fev.effect == 100 and fev.registered_effect == 0
    table(check, "target.csv", write)
    table(ci[ci.endpoint == "fibrinogen"], "target_primary.csv", write)
    preds = pd.read_csv(HERE / "forecasts.csv")
    scored = preds.merge(
        check[["endpoint", "effect"]], on="endpoint", validate="many_to_one"
    )
    fev_predictions = scored[scored.endpoint == "fev1_ml"][
        ["method", "step", "forecast"]
    ].copy()
    fev_predictions["error_using_arm_difference"] = (
        fev_predictions.forecast - fev.effect
    ).abs()
    fev_predictions["error_using_reported_contrast"] = (
        fev_predictions.forecast - fev.registered_effect
    ).abs()
    table(fev_predictions, "fev1_rounding.csv", write)
    scored["error"] = scored.forecast - scored.effect
    scored["abs_error"] = scored.error.abs()
    table(scored, "errors.csv", write)
    groups = {
        **dict.fromkeys(CASA[:2], "CASA_symptoms"),
        **dict.fromkeys(CASA[2:], "CASA_impact"),
        **dict.fromkeys(SGRQ, "SGRQ"),
        "fev1_ml": "FEV1_mL",
    }
    scored["family"] = scored.endpoint.map(groups)
    table(
        scored.groupby(["method", "step", "family"], as_index=False)
        .abs_error.mean()
        .rename(columns={"abs_error": "mean_absolute_error"}),
        "scores.csv",
        write,
    )
    pg = measures(results(SOURCE, cache))[4]
    patient = []
    for c in pg["classes"]:
        obs = observations(pg, c)
        a, b = obs.loc[300], obs.loc[0]
        patient.append(
            difference(
                c["title"], SOURCE, int(a.value), int(a.n), int(b.value), int(b.n)
            )
        )
    for trial, record in [(SOURCE, results(SOURCE, cache)), (TARGET, target)]:
        groups = record["adverseEventsModule"]["eventGroups"]
        a = next(g for g in groups if "300 mg" in g["title"])
        b = next(g for g in groups if g["title"] == "Placebo")
        patient.append(
            difference(
                "any serious adverse event",
                trial,
                a["seriousNumAffected"],
                a["seriousNumAtRisk"],
                b["seriousNumAffected"],
                b["seriousNumAtRisk"],
            )
        )
    table(pd.DataFrame(patient), "patient_counts.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    score(a.cache, a.write)

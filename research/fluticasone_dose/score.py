"""Compare frozen probabilities and the randomized clinical contrasts."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm
from trial import (
    DEV,
    ENDPOINTS,
    HELD,
    HERE,
    dose,
    margins,
    measure,
    record,
    save,
)

Z = norm.ppf(0.975)


def wilson(k, n):
    p = k / n
    denom = 1 + Z**2 / n
    mid = (p + Z**2 / (2 * n)) / denom
    radius = Z * np.sqrt(p * (1 - p) / n + Z**2 / (4 * n**2)) / denom
    return mid - radius, mid + radius


def diff(k1, n1, k0, n0):
    a, b = k1 / n1, k0 / n0
    lo1, hi1 = wilson(k1, n1)
    lo0, hi0 = wilson(k0, n0)
    return a - b, a - b - np.hypot(a - lo1, hi0 - b), a - b + np.hypot(hi1 - a, b - lo0)


def clinical(results):
    frame = margins(results)
    wide = (
        frame.pivot(index=["dose", "n"], columns="endpoint", values="affected")
        .reset_index()
        .set_index("dose")
    )
    ae = results["adverseEventsModule"]
    for g in ae["eventGroups"]:
        wide.loc[dose(g["title"]), "any_serious_ae"] = g["seriousNumAffected"]
    flow = results["participantFlowModule"]
    ids = {
        g["id"]: dose(g["title"])
        for g in flow["groups"]
        if "FF/" in g["title"] or g["title"].startswith("VI ")
    }
    (period,) = [p for p in flow["periods"] if "52" in p["title"]]
    milestones = {m["type"]: m["achievements"] for m in period["milestones"]}
    for s in milestones["STARTED"]:
        if s["groupId"] in ids:
            assert int(s["numSubjects"]) == wide.at[ids[s["groupId"]], "n"]
    for s in milestones["NOT COMPLETED"]:
        if s["groupId"] in ids:
            wide.loc[ids[s["groupId"]], "not_completed"] = int(s["numSubjects"])
    # Exact Fréchet bounds given only the two separate participant counts.
    wide["free_both_min"] = (wide.n - wide.exacerbation - wide.serious_pneumonia).clip(
        lower=0
    )
    wide["free_both_max"] = wide.n - wide[ENDPOINTS].max(axis=1)
    for prefix, name in [
        ("Annual Rate of Moderate", "annual_exacerbation_rate"),
        ("Annual Rate of Exacerbations Requiring", "annual_steroid_treated_rate"),
        ("Change From Baseline in Trough FEV1", "fev1_change_l"),
    ]:
        m = measure(results, prefix)
        doses = {g["id"]: dose(g["title"]) for g in m["groups"]}
        for s in m["classes"][0]["categories"][0]["measurements"]:
            d = doses[s["groupId"]]
            wide.loc[d, name] = float(s["value"])
            if "spread" in s:
                wide.loc[d, name + "_se"] = float(s["spread"])
            else:
                wide.loc[d, name + "_lo"] = float(s["lowerLimit"])
                wide.loc[d, name + "_hi"] = float(s["upperLimit"])
    assert wide[["any_serious_ae", "not_completed"]].notna().all().all()
    return wide.reset_index()


def score(cache, write):
    forecasts = pd.read_csv(HERE / "forecasts.csv")
    clinical_rows = []
    contrasts = []
    bounds = []
    registered = []
    for trial_id in [DEV, HELD]:
        r = record(cache, trial_id)
        w = clinical(r).set_index("dose")
        clinical_rows.append(w.reset_index().assign(trial=trial_id))
        for m in r["outcomeMeasuresModule"]["outcomeMeasures"]:
            groups = {g["id"]: dose(g["title"]) for g in m["groups"]}
            for a in m.get("analyses", []):
                ds = sorted(groups[x] for x in a["groupIds"])
                if len(ds) != 2 or ds[0] != 0:
                    continue
                registered.append(
                    (
                        trial_id,
                        m["title"],
                        ds[1],
                        a.get("paramType"),
                        a.get("paramValue"),
                        a.get("ciLowerLimit"),
                        a.get("ciUpperLimit"),
                        a.get("pValue"),
                    )
                )
        for high, low in [(50, 0), (100, 0), (200, 0), (200, 100)]:
            a, b = w.loc[high], w.loc[low]
            bounds.append(
                (
                    trial_id,
                    high,
                    low,
                    a.free_both_min / a.n - b.free_both_max / b.n,
                    a.free_both_max / a.n - b.free_both_min / b.n,
                )
            )
            for outcome in [*ENDPOINTS, "any_serious_ae", "not_completed"]:
                v, lo, hi = diff(a[outcome], a.n, b[outcome], b.n)
                pa, pb = a[outcome] / a.n, b[outcome] / b.n
                variance = pa * (1 - pa) / a.n + pb * (1 - pb) / b.n
                contrasts.append((trial_id, high, low, outcome, v, lo, hi, variance))
    rd = pd.DataFrame(
        contrasts,
        columns=[
            "trial",
            "higher_dose",
            "lower_dose",
            "outcome",
            "difference",
            "lo95",
            "hi95",
            "variance",
        ],
    )
    pooled = []
    for keys, g in rd.groupby(["higher_dose", "lower_dose", "outcome"]):
        weights = 1 / g.variance
        v = np.average(g.difference, weights=weights)
        se = 1 / np.sqrt(weights.sum())
        pooled.append((*keys, v, v - Z * se, v + Z * se))
    ref = margins(record(cache, HELD)).merge(
        forecasts, on=["dose", "endpoint"], validate="one_to_many"
    )
    ref["actual"] = ref.affected / ref.n
    ref["abs_error"] = (ref.risk - ref.actual).abs()
    ref["brier_sum"] = (
        ref.affected * (1 - ref.risk) ** 2 + (ref.n - ref.affected) * ref.risk**2
    )
    scores = []
    decision = []
    for (endpoint, method), g in ref.groupby(["endpoint", "method"]):
        scores.append(
            (
                endpoint,
                method,
                g.n.sum(),
                g.abs_error.mean(),
                g.brier_sum.sum() / g.n.sum(),
            )
        )
        g = g.set_index("dose")
        for hi, lo in [(100, 0), (200, 100)]:
            pred = g.at[hi, "risk"] - g.at[lo, "risk"]
            actual = g.at[hi, "actual"] - g.at[lo, "actual"]
            decision.append(
                (endpoint, method, hi, lo, pred, actual, abs(pred - actual))
            )
    for name, frame in [
        ("clinical_arms", pd.concat(clinical_rows, ignore_index=True)),
        ("trial_differences", rd),
        (
            "pooled_differences",
            pd.DataFrame(
                pooled,
                columns=[
                    "higher_dose",
                    "lower_dose",
                    "outcome",
                    "difference",
                    "lo95",
                    "hi95",
                ],
            ),
        ),
        (
            "event_free_bounds",
            pd.DataFrame(
                bounds,
                columns=[
                    "trial",
                    "higher_dose",
                    "lower_dose",
                    "minimum_difference",
                    "maximum_difference",
                ],
            ),
        ),
        (
            "registered_comparisons",
            pd.DataFrame(
                registered,
                columns=[
                    "trial",
                    "outcome",
                    "dose_vs_vi",
                    "measure",
                    "estimate",
                    "lo95",
                    "hi95",
                    "p",
                ],
            ),
        ),
        ("held_risks", ref),
        (
            "held_scores",
            pd.DataFrame(
                scores,
                columns=[
                    "endpoint",
                    "method",
                    "n",
                    "mean_absolute_risk_error",
                    "brier",
                ],
            ),
        ),
        (
            "held_contrasts",
            pd.DataFrame(
                decision,
                columns=[
                    "endpoint",
                    "method",
                    "higher_dose",
                    "lower_dose",
                    "predicted",
                    "observed",
                    "abs_error",
                ],
            ),
        ),
    ]:
        save(name + ".csv", frame, write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    score(a.cache, a.write)

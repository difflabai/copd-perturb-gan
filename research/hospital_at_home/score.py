"""Score frozen forecasts and reconstruct randomized comparisons from aggregate data."""

import argparse
from itertools import product
from math import hypot, sqrt
from statistics import NormalDist

import numpy as np
from study import load, save

Z = NormalDist().inv_cdf(0.975)
BASELINES = ("prevalence", "published", "jeffreys", "logistic")


def wilson(k, n):
    p = k / n
    center = p + Z**2 / (2 * n)
    half = Z * sqrt((p * (1 - p) + Z**2 / (4 * n)) / n)
    return [
        max(0, (center - half) / (1 + Z**2 / n)),
        min(1, (center + half) / (1 + Z**2 / n)),
    ]


def comparison(events, sizes):
    """Home minus ward risk with the Newcombe independent-arm score interval."""
    rates = [k / n for k, n in zip(events, sizes, strict=True)]
    (low_a, high_a), (low_b, high_b) = (
        wilson(k, n) for k, n in zip(events, sizes, strict=True)
    )
    a, b = rates
    diff = a - b
    return {
        "events": events,
        "sizes": sizes,
        "difference": diff,
        "ci": [
            diff - hypot(a - low_a, high_b - b),
            diff + hypot(high_a - a, b - low_b),
        ],
    }


def selected(n, d, index):
    size = int(n[index].sum())
    events = int(d[index].sum())
    return {
        "scores": np.flatnonzero(index).tolist(),
        "patients": size,
        "deaths": events,
        "risk": events / size if size else None,
        "ci": wilson(events, size) if size else None,
    }


def external(counts, forecasts):
    n, d = (np.array(counts[key]) for key in ["patients", "died"])
    alive = n - d
    score = np.arange(len(n))
    low = score <= 1
    results = {}
    for name, estimates in forecasts.items():
        p = np.array(estimates)[np.minimum(score, 5)]
        loss = d * (1 - p) ** 2 + alive * p**2
        pairs = d[:, None] * alive[None, :]
        wins = (p[:, None] > p[None, :]) + 0.5 * (p[:, None] == p[None, :])
        results[name] = {
            "brier": float(loss.sum() / n.sum()),
            "low_brier": float(loss[low].sum() / n[low].sum()),
            "auc": float((wins * pairs).sum() / pairs.sum()),
            "low_forecast": float(np.average(p[low], weights=n[low])),
            "thresholds": {str(t): selected(n, d, p <= t) for t in [0.02, 0.05]},
        }
    advance = {
        key: all(results["primary_3000"][key] < results[b][key] for b in BASELINES)
        for key in ["brier", "low_brier"]
    }
    return {
        "rules": {str(k): selected(n, d, score <= k) for k in range(7)},
        "models": results,
        "primary_beats_all": advance,
    }


def score_subgroups(trial):
    """Enumerate every score-by-outcome table compatible with the randomized margins."""
    sizes = trial["analyzed"]
    n1 = trial["score_one"]
    n0 = [size - one for size, one in zip(sizes, n1, strict=True)]
    readmitted = trial["readmitted90"]
    support = [
        range(max(0, k - zero), min(one, k) + 1)
        for k, zero, one in zip(readmitted, n0, n1, strict=True)
    ]
    w = sum(n1) / sum(sizes)
    compatible = []
    for home, ward in product(*support):
        d1 = home / n1[0] - ward / n1[1]
        d0 = (readmitted[0] - home) / n0[0] - (readmitted[1] - ward) / n0[1]
        compatible.append([d0, d1, (1 - w) * d0 + w * d1])
    return {
        key: [min(vals), max(vals)]
        for key, vals in zip(
            ["score_zero", "score_one", "standardized"], zip(*compatible), strict=True
        )
    }


def symptom_response(row, sizes):
    a, b = row["responders"]
    h, u = row["assessed"]
    return {
        "observed": comparison([a, b], [h, u]),
        "missing_worst_for_home": comparison([a, b + sizes[1] - u], sizes),
        "missing_best_for_home": comparison([a + sizes[0] - h, b], sizes),
    }


def clinical(trial):
    sizes = trial["analyzed"]
    r, u = trial["readmitted90"]
    returns = sum(trial["acute_returns"])
    overnight = trial["acute_returns"][1]
    endpoints = {
        key: comparison(trial[key], sizes)
        for key in ["readmitted90", "ed90", "deaths14", "deaths90"]
    }
    for key, k in [("all_returns", returns), ("overnight", overnight)]:
        endpoints[key] = [
            comparison([x, u], sizes) for x in (max(r, k), min(sizes[0], r + k))
        ]
    randomized = trial["randomized"]
    endpoints["readmission_with_exclusions"] = [
        comparison([x, u], randomized) for x in (r, r + randomized[0] - sizes[0])
    ]
    earlier = trial["davies"]
    davies = {
        key: comparison(earlier[key], earlier["analyzed"])
        for key in ["readmitted90", "deaths90"]
    }
    mortality = [endpoints["deaths90"], davies["deaths90"]]
    # Mantel-Haenszel risk difference and independent-strata MOVER interval.
    w = np.array([np.prod(row["sizes"]) / sum(row["sizes"]) for row in mortality])
    w /= w.sum()
    d = np.array([row["difference"] for row in mortality])
    lo, hi = np.array([row["ci"] for row in mortality]).T
    pooled = float(w @ d)
    costs = trial["cost"]
    saving = costs["overall"][1] - costs["overall"][0]
    bed_saving = costs["bed"][1] - costs["bed"][0]
    other = bed_saving - saving
    days = {k: v[1][0] - v[0][0] for k, v in trial["mean_sd_bed_days"].items()}
    return {
        "outcomes": endpoints,
        "davies": davies,
        "pooled_mortality": {
            "difference": pooled,
            "ci": [
                pooled - np.linalg.norm(w * (d - lo)),
                pooled + np.linalg.norm(w * (hi - d)),
            ],
        },
        "readmission_by_score_bounds": score_subgroups(trial),
        "cat": {day: symptom_response(row, sizes) for day, row in trial["cat"].items()},
        "cat90_including_two_ineligible": symptom_response(
            trial["cat"]["90"], randomized
        ),
        "days_saved": {**days, "after_index": days["total"] - days["index"]},
        "service_cost": {
            "mean_saving": saving,
            "non_bed_extra": other,
            "break_even_value_per_day": other / days["total"],
            "day_value_for_margin": (other - costs["margin"]) / days["total"],
            "home_visit_budget_at_zero_bed_value": costs["home_visits_travel"][0]
            - other,
        },
    }


def analyze():
    cohorts = {
        name: external(counts, load("forecasts"))
        for name, counts in load("validation").items()
    }
    return {
        "external": cohorts,
        "advance_model": all(
            all(r["primary_beats_all"].values()) for r in cohorts.values()
        ),
        "trial": clinical(load("trial")),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    save("results", analyze(), p.parse_args().write)

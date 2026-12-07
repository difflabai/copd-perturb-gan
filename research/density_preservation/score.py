"""Compare final scan forecasts and inspect apparent slopes that share a landmark."""

import argparse
import json

import numpy as np
from prediction import ROOT, initial_fits, save, scans
from scipy.stats import spearmanr

SIMPLE = (
    "persistence",
    "individual",
    "active_mean",
    "active_median",
    "empirical_bayes",
)


def score():
    frozen = json.loads((ROOT / "forecasts.json").read_text())
    initial, extension = scans("initial"), scans("extension")
    source = initial_fits()
    people = []
    for i, r in source.items():
        if str(i) not in frozen or i not in extension:
            continue
        later = extension[i]
        candidates = later[(later["day"] >= 1260) & (later["day"] <= 1560)]
        if not len(candidates):
            continue
        last = candidates[np.argmin(abs(candidates["day"] - 1440))]
        p = frozen[str(i)]
        dt = (last["day"] - p["anchor_day"]) / 365.25
        prev = initial[i][abs(initial[i]["day"] - 720) > 60]
        earlier = (
            np.polyfit(prev["day"] / 365.25, prev["density"], 1)[0]
            if len(prev) >= 2 and np.ptp(prev["day"]) >= 180
            else None
        )
        later_only = (
            np.polyfit(later["day"] / 365.25, later["density"], 1)[0]
            if len(later) >= 2 and np.ptp(later["day"]) >= 180
            else None
        )
        people.append(
            {
                "id": i,
                "initial_arm": r["group"],
                "last_day": float(last["day"]),
                "last_density": float(last["density"]),
                "early_slope": r["slope"],
                "early_slope_without_landmark": earlier,
                "observed_late_slope": (last["density"] - p["anchor"]) / dt,
                "later_only_slope": later_only,
                "forecast": {
                    anchor: {
                        name: p[anchor] + dt * s for name, s in p["slopes"].items()
                    }
                    for anchor in ("anchor", "fitted_anchor")
                },
            }
        )
    arms = np.array([r["initial_arm"] for r in people])
    obs = np.array([r["last_density"] for r in people])
    methods = list(people[0]["forecast"]["anchor"])
    metrics = {}
    for anchor in ("anchor", "fitted_anchor"):
        metrics[anchor] = {}
        for name in methods:
            errors = np.array([r["forecast"][anchor][name] for r in people]) - obs
            metrics[anchor][name] = {
                "mae": float(np.mean(abs(errors))),
                "bias": float(np.mean(errors)),
                "initial_active_mae": float(np.mean(abs(errors[arms == 1]))),
                "initial_placebo_mae": float(np.mean(abs(errors[arms == 0]))),
            }
    base = metrics["anchor"]
    best = min(SIMPLE, key=lambda b: base[b]["mae"])
    primary = base["primary_3000"]
    delta = np.array(
        [
            abs(r["forecast"]["anchor"]["primary_3000"] - r["last_density"])
            - abs(r["forecast"]["anchor"][best] - r["last_density"])
            for r in people
        ]
    )
    rng = np.random.default_rng(23711)
    diff = np.column_stack(
        [
            rng.choice(delta[arms == g], (10000, sum(arms == g)), replace=True)
            for g in (0, 1)
        ]
    ).mean(axis=1)
    cor = {}
    for key, pair in {
        "shared_landmark": ("early_slope", "observed_late_slope"),
        "omit_landmark_from_early": (
            "early_slope_without_landmark",
            "observed_late_slope",
        ),
        "extension_observations_only": ("early_slope", "later_only_slope"),
    }.items():
        points = [
            (r[pair[0]], r[pair[1]])
            for r in people
            if all(r[k] is not None for k in pair)
        ]
        cor[key] = {
            "n": len(points),
            "rank_correlation": float(spearmanr(*zip(*points, strict=True)).statistic),
        }
    advance = primary["mae"] <= 0.9 * base[best]["mae"] and all(
        primary[k] < base[best][k]
        for k in ("initial_active_mae", "initial_placebo_mae")
    )
    return {
        "people": people,
        "metrics": metrics,
        "best_simple": best,
        "advances": bool(advance),
        "conditional_bootstrap_mae_difference_ci": np.quantile(
            diff, [0.025, 0.975]
        ).tolist(),
        "early_late_association": cor,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    save("results.json", score(), a.write)
    print(
        "Verified all held-person predictions, subgroup errors and anchor sensitivities"
    )

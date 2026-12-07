"""Score repeat-period risk by early status and independent group mean predictions."""

import argparse
from statistics import mean

import numpy as np
from joint import possibilities, reconstruct
from source import load, record


def brier(table, probabilities):
    return sum(
        k * (1 - p) ** 2 + (n - k) * p**2
        for n, k, p in zip(
            table["total_by_early"],
            table["events_by_early"],
            probabilities,
            strict=True,
        )
    ) / sum(table["total_by_early"])


def evaluate_period(source, ever, methods):
    fitted = reconstruct(source)
    n_negative, n_positive = fitted["total_by_early"]
    late = source["late_positive"]

    def metrics(c):
        missed, detected = c["events_by_early"]
        return {
            "missed": missed,
            "sensitivity": detected / late,
            "negative_predictive_value": 1 - missed / n_negative,
            "risk_if_early_positive": detected / n_positive,
            "brier": {m: brier(c, p) for m, p in methods.items()},
        }

    sets = {}
    for label, limit in [("margins_only", None), ("margins_and_ever", ever)]:
        sets[label] = [
            dict(both=c["both"], **metrics(c)) for c in possibilities(source, limit)
        ]
    return {"inferred": fitted, "metrics": metrics(fitted), **sets}


def cross_study(target):
    source = load("legacy.json")
    strata = []
    for s in source["strata"]:
        oxygen, air = np.array(s["oxygen"]), np.array(s["air"])
        strata.append((oxygen - oxygen[0] - air + air[0]) * source["mmhg_per_kpa"])
    pooled = np.average(strata, axis=0, weights=[s["n"] for s in source["strata"]])
    comparisons = []
    for i, t in enumerate(source["minutes_from_start"][1:], 1):
        observed = target[str(t)][0]
        comparisons.append(
            {
                "minute": t,
                "arterial_no_retention": float(strata[0][i]),
                "arterial_retention": float(strata[1][i]),
                "pooled": float(pooled[i]),
                "adjusted_transcutaneous": observed,
                "observed_interval": target[str(t)][1:],
            }
        )
    return {
        "timepoints": comparisons,
        "source_mix_mae_mmhg": mean(
            abs(r["pooled"] - r["adjusted_transcutaneous"]) for r in comparisons
        ),
        "no_difference_mae_mmhg": mean(
            abs(r["adjusted_transcutaneous"]) for r in comparisons
        ),
        "stable_crossover_35min": 3.1,
        "hospitalized_35min": target["35"][0],
    }


def evaluate():
    data = load("observations.json")
    counts = data["threshold_counts"]
    ever = counts["At any time point"]["oxygen"][0]
    methods = load("forecasts.json")["late_risk"]
    first = load("first_period.json")
    second = {
        "n": 45,
        "early_positive": counts["26"]["oxygen"][0],
        "late_positive": counts["35"]["oxygen"][0],
        "paired_difference_percent_ci": [-3.3, 20.9],
        "paired_p": 0.15,
    }
    if (first["early_positive"], first["late_positive"]) != (
        counts["6"]["oxygen"][0],
        counts["15"]["oxygen"][0],
    ):
        raise ValueError("First-period input differs from supplement")
    one = evaluate_period(first, ever, methods)
    two = evaluate_period(second, ever, methods)
    simple = set(methods) - {"primary", "challenger"}

    def wins(row):
        return row["brier"]["primary"] < min(row["brier"][m] for m in simple)

    main = wins(two["metrics"])
    all_tables = all(wins(r) for r in two["margins_and_ever"])
    capillary = data["paired_capillary_35min"]
    cap_positive = sum(e for e, _ in capillary.values())
    max_joint_positive = sum(
        min(e, counts["35"][arm][0]) for arm, (e, _) in capillary.items()
    )
    return {
        "first": one,
        "capillary_35min": {
            "capillary_positive": cap_positive,
            "minimum_missed_by_transcutaneous": cap_positive - max_joint_positive,
            "max_sensitivity_for_capillary_rise": max_joint_positive / cap_positive,
        },
        "second": two,
        "primary_beats_baselines_on_reconstruction": main,
        "primary_beats_baselines_across_feasible_tables": all_tables,
        "advance": main and all_tables,
        "cross_study": cross_study(data["adjusted_co2_difference_mmhg_and_95ci"]),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    record("results.json", evaluate(), parser.parse_args().write)

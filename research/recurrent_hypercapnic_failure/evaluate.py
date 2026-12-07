"""Score RESCUE forecasts and bound Danish patient outcomes and treatment interactions."""

import argparse
import json
from itertools import product
from math import sqrt
from statistics import NormalDist

import numpy as np
from order_stats import METHODS, count_options
from statsmodels.stats.proportion import confint_proportions_2indep

from data import ROOT, counts, record

Z = NormalDist().inv_cdf(0.975)


def span(values):
    return [min(values), max(values)]


def effect(k, n):
    ci = confint_proportions_2indep(k[0], n[0], k[1], n[1], method="newcomb")
    return {
        "counts": [int(i) for i in k],
        "niv_minus_control": k[0] / n[0] - k[1] / n[1],
        "interval_95": list(ci),
    }


def time_summary(arms):
    times, means = [], []
    for arm in arms:
        n = arm["number_at_risk"][0]
        days = arm["event_days_approx"]
        times.append(np.asarray(days + [365.0] * (n - len(days))))
        means.append(times[-1].mean())
    gap = means[0] - means[1]
    margin = Z * sqrt(sum(x.var(ddof=1) / len(x) for x in times))
    # Shift every drop by one day in opposite directions between trial arms.
    pixel_margin = sum(a["event_count"] / a["number_at_risk"][0] for a in arms)
    return {
        "arm_mean_days": means,
        "difference_days": gap,
        "sampling_interval_95": [gap - margin, gap + margin],
        "one_day_reading_sensitivity": [gap - pixel_margin, gap + pixel_margin],
    }


def models():
    n, k, _ = counts()
    probabilities = {
        "source_arm": k / n,
        "source_pooled": np.repeat(k.sum() / n.sum(), 2),
    }
    for variant in ("primary", "challenger"):
        fits = [
            json.loads((ROOT / "fits" / f"mortality-{variant}-{seed}.json").read_text())
            for seed in (22, 251)
        ]
        probabilities[variant] = np.mean(
            [np.asarray(f["event_draws"]) / f["draws"] for f in fits], axis=0
        )
    return probabilities


def allocations(
    size,
    high,
    composite,
    deaths,
    counts_a,
    counts_r,
    rescue,
    low_deaths=0,
    low_survivors=0,
):
    """A denotes a patient with an AHRF readmission, R any respiratory readmission, and A is a subset of R."""
    broad_unions = set()
    differences = {}
    observed_a = set()
    for a in counts_a:
        if not max(rescue, composite - deaths) <= a <= composite:
            continue
        both = a + deaths - composite
        cells = [
            both,
            deaths - both,
            a - both,
            size - composite,
        ]  # dead A, dead without A, alive A, alive without A
        extras = [r - a for r in counts_r if r >= a]
        if not extras:
            continue
        observed_a.add(a)
        for extra in extras:
            # Additional respiratory admissions among people who died or survived without AHRF.
            for dead_extra in range(max(0, extra - cells[3]), min(extra, cells[1]) + 1):
                broad_unions.add(composite + extra - dead_extra)
        for ha, hd, hs in product(*(range(min(high, x) + 1) for x in cells[:3])):
            hn = high - ha - hd - hs
            if not 0 <= hn <= cells[3]:
                continue
            if (
                deaths - ha - hd < low_deaths
                or size - high - (deaths - ha - hd) < low_survivors
            ):
                continue
            high_events = ha + hs
            # Control-minus-NIV benefit in the prior-history group minus benefit in the rest.
            diff = high_events / high - (a - high_events) / (size - high)
            differences[diff] = {
                "with_history": [ha, hd, hs, hn],
                "without_history": [c - h for c, h in zip(cells, [ha, hd, hs, hn])],
            }
    return {
        "any_ahrf": span(observed_a),
        "broad_composite": span(broad_unions),
        "differential": [(v, differences[v]) for v in span(differences)],
    }


def possible_tables(study, primary, deaths, method, tol, apply_intermittent):
    n = study["randomized"]
    results = []
    for i, total in enumerate(n):
        options_a = count_options(
            total, study["table_3_ahrf_admission_quartiles"][i], method, tol
        )
        options_r = count_options(
            total, study["table_3_respiratory_admission_quartiles"][i], method, tol
        )
        apply = apply_intermittent and i == 0
        results.append(
            allocations(
                total,
                study["table_1_frequent_prior_ahrf"][i],
                primary[i],
                deaths[i],
                {a for a, _ in options_a},
                {r for r, _ in options_r},
                study["usual_care_rescue_after_recurrence"] if i == 1 else 0,
                study["niv_intermittent_deaths"] if apply else 0,
                study["niv_intermittent"] - study["niv_intermittent_deaths"]
                if apply
                else 0,
            )
        )
    return results


def compare_ranges(options, n, src):
    # Source composite percentages are direct forecasts; no fitted composite or derived source counts.
    q = np.array(src["respiratory_readmission_or_death_percent"]) / 100
    q_pooled = np.repeat(np.average(q, weights=src["randomized"]), 2)
    gaps, scores, pooled_scores = [], [], []
    for events in product(*(o["broad_composite"] for o in options)):
        k = np.asarray(events)
        scores.append(float((k @ (1 - 2 * q) + n @ (q * q)) / sum(n)))
        pooled_scores.append(
            float((k @ (1 - 2 * q_pooled) + n @ (q_pooled * q_pooled)) / sum(n))
        )
        gaps.append(scores[-1] - pooled_scores[-1])
    a, b = options
    extremes = []
    for j in (0, 1):
        control, niv = b["differential"][j], a["differential"][1 - j]
        extremes.append(
            {"interaction": control[0] - niv[0], "niv": niv[1], "control": control[1]}
        )
    return {
        "any_ahrf_counts": [a["any_ahrf"], b["any_ahrf"]],
        "fewer_with_any_ahrf": [
            b["any_ahrf"][0] / n[1] - a["any_ahrf"][1] / n[0],
            b["any_ahrf"][1] / n[1] - a["any_ahrf"][0] / n[0],
        ],
        "respiratory_readmission_or_death_counts": [
            a["broad_composite"],
            b["broad_composite"],
        ],
        "broad_source_arm_brier": span(scores),
        "broad_source_pooled_brier": span(pooled_scores),
        "broad_paired_brier_difference": span(gaps),
        "interaction_examples": extremes,
    }


def evaluate():
    study = json.loads((ROOT / "denmark.json").read_text())
    source = json.loads((ROOT / "rescue.json").read_text())
    curves = json.loads((ROOT / "figures.json").read_text())
    n = np.asarray(study["randomized"])
    primary = [a["event_count"] for a in curves["ahrf_or_death"]["arms"]]
    death = [a["event_count"] for a in curves["death"]["arms"]]
    probabilities = models()
    results = {
        "ahrf_or_death": effect(primary, n),
        "death_counts_at_90_from_curves": [
            sum(d <= 90 for d in a["event_days_approx"])
            for a in curves["death"]["arms"]
        ],
        "probabilities": {k: v.tolist() for k, v in probabilities.items()},
        "time": {k: time_summary(v["arms"]) for k, v in curves.items()},
        "history_and_rescue_quartile_check": {},
    }
    # Count maxima across several published-data conventions; do not force contradictory sources to agree.
    for tol in (0.0, 0.5):
        maxima = []
        for i, total in enumerate(study["randomized"]):
            options = [
                pair
                for method in METHODS
                for pair in count_options(
                    total, study["table_1_prior_ahrf_quartiles"][i], method, tol
                )
            ]
            maxima.append(max(pair[1] for pair in options))
        ctrl = [
            pair
            for method in METHODS
            for pair in count_options(
                int(n[1]), study["table_3_ahrf_admission_quartiles"][1], method, tol
            )
        ]
        results["history_and_rescue_quartile_check"][str(tol)] = {
            "max_prior_at_least_two": maxima,
            "max_control_followup_at_least_two": max(pair[1] for pair in ctrl),
        }
    for name, deaths in [
        ("mortality_table", study["table_3_deaths_365"]),
        ("mortality_figure", death),
    ]:
        k = np.asarray(deaths)
        scores = {
            key: float((k @ (1 - 2 * q) + n @ (q * q)) / sum(n))
            for key, q in probabilities.items()
        }
        data = {
            "mortality": effect(deaths, n),
            "alive_after_ahrf": effect(np.asarray(primary) - k, n),
            "alive_without_ahrf": effect(n - primary, n),
            "mortality_brier": scores,
            "bounds": {},
        }
        # Repeat without either admission quartile or the two-admission rescue threshold.
        # An actual rescue after recurrent AHRF establishes at least one readmission.
        for description, rescue in (
            ("no_quartiles", study["usual_care_rescue_after_recurrence"]),
            ("no_quartiles_or_rescue", 0),
        ):
            loose = [
                allocations(
                    int(total),
                    study["table_1_frequent_prior_ahrf"][i],
                    primary[i],
                    int(k[i]),
                    range(int(total) + 1),
                    range(int(total) + 1),
                    rescue if i == 1 else 0,
                )
                for i, total in enumerate(n)
            ]
            data["bounds"][description] = compare_ranges(loose, n, source)
        for method in METHODS:
            for tol in (0.0, 0.5):
                key = f"{method}_tolerance_{tol}"
                options = possible_tables(study, primary, deaths, method, tol, False)
                data["bounds"][key] = compare_ranges(options, n, source)
        options = possible_tables(
            study, primary, deaths, "averaged_inverted_cdf", 0.0, True
        )
        data["intermittent_eligibility_sensitivity"] = compare_ranges(
            options, n, source
        )["interaction_examples"]
        results[name] = data
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    record(ROOT / "results.json", evaluate(), parser.parse_args().write)

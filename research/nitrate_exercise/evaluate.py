"""Evaluate paired exercise outcomes and locked forecasts for the reserved crossover sequences."""

import argparse
import hashlib
import json
from math import sqrt
from pathlib import Path
from statistics import mean, median, variance

from scipy.stats import t
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from source import ROOT, SEQUENCES, archive, load, training


def clinical(pairs):
    by_order = {s: [p.gain / 100 for p in pairs if p.sequence == s] for s in SEQUENCES}
    means = {s: mean(values) for s, values in by_order.items()}
    tau = (means["placebo_first"] + means["nitrate_first"]) / 2
    period = (means["placebo_first"] - means["nitrate_first"]) / 2
    parts = [variance(values) / len(values) / 4 for values in by_order.values()]
    df = sum(parts) ** 2 / sum(
        v * v / (len(data) - 1)
        for v, data in zip(parts, by_order.values(), strict=True)
    )
    margin = float(t.ppf(0.975, df)) * sqrt(sum(parts))
    overlaps = {}
    for label, min_change in (("any_lower", 0), ("at_least_one_lower", 1)):
        cells = {
            "lower_o2_and_time_gain": 0,
            "lower_o2_without_time_gain": 0,
            "other_o2_and_time_gain": 0,
            "other_o2_without_time_gain": 0,
        }
        for p in pairs:
            reduction = p.placebo_oxygen - p.nitrate_oxygen
            lower = reduction > 0 if min_change == 0 else reduction >= min_change
            key = ("lower_o2" if lower else "other_o2") + (
                "_and_time_gain" if p.responder else "_without_time_gain"
            )
            cells[key] += 1
        overlaps[label] = cells
    return {
        "completers": len(pairs),
        "current_smokers": sum(p.current_smoker for p in pairs),
        "mean_pack_years": mean(p.pack_years for p in pairs),
        "baseline_peak_saturation_range": [
            min(p.peak_saturation for p in pairs),
            max(p.peak_saturation for p in pairs),
        ],
        "baseline_peak_saturation_below_90": sum(p.peak_saturation < 90 for p in pairs),
        "median_times_minutes": {
            key: median(getattr(p, key + "_time") / 100 for p in pairs)
            for key in ("placebo", "nitrate")
        },
        "median_paired_change_minutes": median(p.gain for p in pairs) / 100,
        "sequence_means_minutes": means,
        "sequence_adjusted_change_minutes": tau,
        "sequence_adjusted_95ci": [tau - margin, tau + margin],
        "period_two_minus_one_minutes": period,
        "period_difference_95ci": [period - margin, period + margin],
        "any_time_gain": sum(p.gain > 0 for p in pairs),
        "gain_over_60s": sum(p.responder for p in pairs),
        "gain_over_101s": sum(3 * p.gain > 505 for p in pairs),
        "gain_over_33pct": sum(100 * p.gain > 33 * p.placebo_time for p in pairs),
        "loss_over_60s": sum(p.gain < -100 for p in pairs),
        "oxygen_and_endurance": overlaps,
        "mean_oxygen_difference_ml_kg_min": mean(
            p.nitrate_oxygen - p.placebo_oxygen for p in pairs
        ),
        "mean_diastolic_pressure_difference_in_change": mean(
            p.nitrate_dbp_change - p.placebo_dbp_change for p in pairs
        ),
    }


def model_predictions(held, histograms, strata):
    specfile = ROOT.parent / "replication_priorities/inputs/formulation.json"
    spec = json.loads(specfile.read_text())
    digest = hashlib.sha256(specfile.read_bytes()).hexdigest()
    source_hash = hashlib.sha256(
        (ROOT / "training" / f"{held}.json").read_bytes()
    ).hexdigest()
    sizes = [sum(n for _, n in group) for group in histograms]
    result = {}
    for variant in spec["variants"]:
        hits = []
        for seed in spec["seeds"]:
            record = json.loads(
                (ROOT / "fits" / f"{held}-{variant}-{seed}.json").read_text()
            )
            if (
                record["release"],
                record["variant"],
                record["seed"],
                record["held_sequence"],
                record["formulation_sha256"],
                record["training_sha256"],
                record["draws_per_stratum"],
                record["training_people"],
            ) != (
                spec["release"],
                variant,
                seed,
                held,
                digest,
                source_hash,
                4096,
                sizes,
            ):
                raise ValueError(
                    "Fit differs from registered input, arm or formulation"
                )
            counts = record["responder_draws"]
            if len(counts) != 2 or any(
                type(v) is not int or not 0 <= v <= 4096 for v in counts
            ):
                raise ValueError("Invalid readout")
            hits.append(counts)
        result[variant] = [mean(h[g] for h in hits) / 4096 for g in strata]
    return result


def forecasts(pairs, held):
    train = [p for p in pairs if p.sequence != held]
    test = [p for p in pairs if p.sequence == held]
    design = training(pairs, held)
    archive(ROOT / "training" / f"{held}.json", design, False)
    cutoff = design["training_median_saturation"]
    strata = [int(p.peak_saturation >= cutoff) for p in test]

    def rate(group):
        return (sum(p.responder for p in group) + 0.5) / (len(group) + 1)

    overall = rate(train)
    rates = [
        rate([p for p in train if int(p.peak_saturation >= cutoff) == g])
        for g in (0, 1)
    ]
    logistic = [overall] * len(test)
    if len({p.responder for p in train}) == 2:
        model = make_pipeline(
            StandardScaler(),
            LogisticRegression(C=1, solver="lbfgs", tol=1e-10, max_iter=1000),
        )
        model.fit([[p.peak_saturation] for p in train], [p.responder for p in train])
        logistic = model.predict_proba([[p.peak_saturation] for p in test])[
            :, 1
        ].tolist()
    predictions = {
        "pooled_rate": [overall] * len(test),
        "stratum_rate": [rates[g] for g in strata],
        "continuous_logistic": logistic,
        **model_predictions(held, design["gain_histograms"], strata),
    }
    return {
        key: list(zip(test, values, strict=True)) for key, values in predictions.items()
    }


def score(rows):
    offers = [p for p, risk in rows if risk >= 0.5]
    return {
        "people": len(rows),
        "responders": sum(p.responder for p, _ in rows),
        "brier": mean((risk - p.responder) ** 2 for p, risk in rows),
        "selected": len(offers),
        "responders_selected": sum(p.responder for p in offers),
        "time_gain_minutes_per_completer": sum(p.gain for p in offers)
        / 100
        / len(rows),
    }


def evaluate(pairs):
    by_order = {held: forecasts(pairs, held) for held in SEQUENCES}
    combined = {
        m: score([row for methods in by_order.values() for row in methods[m]])
        for m in next(iter(by_order.values()))
    }
    uniform = mean(p.gain / 100 for p in pairs)
    primary = combined["primary"]
    return {
        "clinical": clinical(pairs),
        "prediction": {
            "each_held_sequence": {
                s: {m: score(rows) for m, rows in preds.items()}
                for s, preds in by_order.items()
            },
            "pooled": combined,
            "all_nitrate_time_gain_minutes": uniform,
            "all_placebo_time_gain_minutes": 0.0,
            "advance_primary": all(
                primary["brier"] < combined[m]["brier"]
                for m in ("pooled_rate", "stratum_rate", "continuous_logistic")
            )
            and primary["time_gain_minutes_per_completer"] > max(0, uniform),
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workbook", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    archive(ROOT / "results.json", evaluate(load(args.workbook)), args.write)

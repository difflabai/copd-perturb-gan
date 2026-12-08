"""Score archived first-assay decisions using the remaining measured drug outcomes."""

import argparse
from itertools import product

import numpy as np
import pandas as pd
from panel import DRUGS, HERE, table


def observed():
    current = pd.read_csv(HERE.parent / "measured.csv")
    current["effect"] = current.current - current.vehicle
    mucus = pd.read_csv(HERE / "mucus_pairs.csv")
    return {
        "current": current.pivot(index="donor", columns="drug", values="effect"),
        "transport": mucus.set_index("donor")[["ivacaftor", "SK-POT1"]],
    }


def metric(d, choice, threshold):
    first = max(0, d["ivacaftor"])
    best = max(0, d.max())
    if choice == "stop":
        achieved, extra = first, 0
    elif choice == "both":
        achieved, extra = best, 2
    else:
        achieved, extra = max(first, d[choice]), 1
    missing_gain = best - first >= threshold and achieved - first < threshold
    return np.array(
        [
            extra,
            achieved,
            best - achieved,
            achieved / best if best > 0 else np.nan,
            float(best >= threshold and achieved < threshold),
            float(missing_gain),
            float(best >= threshold and achieved < 0.8 * best),
        ]
    )


def evaluate(write):
    outcomes = observed()
    selected = pd.read_csv(HERE / "selections.csv", dtype={"seed": str})
    preds = pd.read_csv(HERE / "predictions.csv", dtype={"seed": str})
    comparison = []
    for r in preds.itertuples():
        d = outcomes[r.assay].loc[r.donor]
        true = d[r.drug]
        gain = true - max(0, d["ivacaftor"])
        comparison.append(
            (
                r.assay,
                r.donor,
                r.method,
                r.view,
                r.seed,
                r.updates,
                r.drug,
                true,
                gain,
                r.predicted_effect,
                r.expected_positive_gain,
                abs(r.predicted_effect - true),
                abs(r.expected_positive_gain - max(0, gain)),
                *(
                    (p - float(gain >= t)) ** 2
                    for p, t in zip((r.p_gain_0_5, r.p_gain_1, r.p_gain_2), (0.5, 1, 2))
                ),
            )
        )
    scored = pd.DataFrame(
        comparison,
        columns=[
            "assay",
            "donor",
            "method",
            "view",
            "seed",
            "updates",
            "drug",
            "effect",
            "gain",
            "predicted_effect",
            "predicted_positive_gain",
            "effect_error",
            "positive_gain_error",
            "brier_0_5",
            "brier_1",
            "brier_2",
        ],
    )
    table(scored, "prediction_errors.csv", write)
    table(
        scored.groupby(["assay", "method", "view", "seed", "updates"])[
            ["effect_error", "positive_gain_error", "brier_0_5", "brier_1", "brier_2"]
        ]
        .mean()
        .reset_index(),
        "forecast_scores.csv",
        write,
    )
    names = [
        "extra_assays",
        "achieved",
        "shortfall",
        "best_fraction",
        "missed_response",
        "missed_extra_gain",
        "below_80_material",
    ]
    details = []
    for r in selected.itertuples(index=False):
        d = outcomes[r.assay].loc[r.donor]
        if r.choice == "random":
            values = np.mean([metric(d, c, r.threshold) for c in DRUGS[1:]], axis=0)
        else:
            values = metric(d, r.choice, r.threshold)
        details.append((*r, *values))
    data = pd.DataFrame(details, columns=[*selected.columns, *names])
    table(data, "donor_decisions.csv", write)
    groups = ["assay", "method", "view", "seed", "updates", "policy", "threshold"]
    summary = (
        data.groupby(groups)
        .agg(
            donors=("donor", "size"),
            extra_assays=("extra_assays", "sum"),
            mean_shortfall=("shortfall", "mean"),
            worst_donor_expected_shortfall=("shortfall", "max"),
            missed_responses=("missed_response", "sum"),
            missed_extra_gains=("missed_extra_gain", "sum"),
            below_80_material=("below_80_material", "sum"),
        )
        .reset_index()
    )
    table(summary, "decision_scores.csv", write)
    # Hold the selected drugs fixed. Perturb each raw measurement once and
    # use the same perturbed vehicle for every vehicle-adjusted response.
    raw = pd.read_csv(HERE.parent / "measured.csv").set_index(["donor", "drug"])
    selected_primary = selected[
        (selected.threshold == 1)
        & (selected.assay == "current")
        & (
            (
                (selected.method == "primary")
                & (selected.view == "both")
                & (selected.seed == "ensemble")
                & (selected.updates == 3000)
            )
            | selected.method.isin(["fixed_icenticaftor", "fixed_glpg"])
        )
    ]
    sensitivity = []
    for r in selected_primary.itertuples():
        block = raw.loc[r.donor].loc[list(DRUGS)]
        means = np.r_[block.vehicle.iloc[0], block.current]
        sem = np.r_[block.vehicle_sem.iloc[0], block.current_sem]
        for scale in [0.5, 1]:
            errs = []
            for signs in product([-1, 1], repeat=4):
                shifted = means + np.array(signs) * sem * scale
                d = pd.Series(shifted[1:] - shifted[0], index=DRUGS)
                errs.append(metric(d, r.choice, 1)[2])
            sensitivity.append(
                (r.donor, r.method, r.policy, r.choice, scale, min(errs), max(errs))
            )
    table(
        pd.DataFrame(
            sensitivity,
            columns=[
                "donor",
                "method",
                "policy",
                "choice",
                "sem_multiplier",
                "minimum_shortfall",
                "maximum_shortfall",
            ],
        ),
        "measurement_sensitivity.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    evaluate(p.parse_args().write)

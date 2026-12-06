"""Score the frozen subgroup forecasts on the separately published trial outcomes."""

import argparse
from statistics import mean

from calibrate import ROOT, read, table


def trial_risk(row):
    if row["km_percent"] and not (row["events"] or row["total"]):
        return float(row["km_percent"]) / 100
    if row["total"] and row["events"] and not row["km_percent"]:
        return int(row["events"]) / int(row["total"])
    raise ValueError("Expected a published event count or a Kaplan–Meier percentage")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    forecasts = {}
    for r in read(ROOT / "forecasts.csv"):
        forecasts.setdefault(r["method"], {})[r["subgroup"], r["arm"]] = float(
            r["probability"]
        )
    observations = read(ROOT / "evaluation.csv")
    actual = {(r["subgroup"], r["arm"]): trial_risk(r) for r in observations}
    if len(observations) != len(actual) or any(
        not 0 <= p <= 1 for p in actual.values()
    ):
        raise ValueError("Invalid external trial observations")
    # The STARR2 overall population contains the low-eosinophil subgroup.
    groups = sorted({g for g, _ in actual if g != "overall"})
    keys = [(g, a) for g in groups for a in ("active", "comparator")]
    scores, effects = [], []
    for method, estimates in forecasts.items():
        errors = []
        for group in groups:
            active, control = (group, "active"), (group, "comparator")
            predicted = estimates[active] - estimates[control]
            observed = actual[active] - actual[control]
            errors.append(abs(predicted - observed))
            effects.append(
                [method, group, f"{100 * predicted:.5f}", f"{100 * observed:.5f}"]
            )
        arm_error = mean(abs(estimates[k] - actual[k]) for k in keys)
        scores.append([method, f"{100 * mean(errors):.5f}", f"{100 * arm_error:.5f}"])
    table(
        ROOT / "trial_scores.csv",
        ["method", "contrast_mae_pp", "arm_mae_pp"],
        scores,
        args.write,
    )
    table(
        ROOT / "trial_effects.csv",
        ["method", "subgroup", "predicted_difference_pp", "observed_difference_pp"],
        effects,
        args.write,
    )


if __name__ == "__main__":
    main()

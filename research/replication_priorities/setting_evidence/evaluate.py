"""Compare mepolizumab forecasts with the randomized COPD-HELP post-discharge data."""

import argparse
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "risk_readout"))
from calibrate import read, table


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    (effects,) = [
        r
        for r in read(ROOT.parent / "inputs/forecasts.csv")
        if r["drug"] == "Mepolizumab"
    ]
    (source,) = [
        r
        for r in read(ROOT.parent / "background_risk/historical.csv")
        if r["program"] == "Mepolizumab"
    ]
    (target,) = [
        r
        for r in read(ROOT / "outcomes.csv")
        if r["outcome"] == "Moderate or severe exacerbations"
    ]
    # Convert the historical annualized rate to a mean over 48 weeks.
    baseline = (
        float(source["control_numerator"]) / float(source["denominator"]) * 48 / 52
    )
    a, c = float(target["adjusted_active_mean"]), float(target["adjusted_placebo_mean"])
    actual = float(target["estimate"])
    rows = []
    for method in (
        "anchor",
        "no_effect",
        "gaussian",
        "empirical",
        "primary",
        "challenger",
    ):
        ratio = math.exp(-float(effects[method]))
        benefit = baseline * (1 - ratio)
        diagnostic = c * (1 - ratio)
        rows.append(
            [
                method,
                *[
                    f"{x:.8f}"
                    for x in (
                        ratio,
                        abs(ratio - actual),
                        baseline,
                        baseline * ratio,
                        benefit,
                        c - a,
                        benefit - (c - a),
                        diagnostic,
                        benefit - diagnostic,
                        diagnostic - (c - a),
                    )
                ],
            ]
        )
    table(
        ROOT / "replication.csv",
        [
            "method",
            "predicted_rate_ratio",
            "absolute_ratio_error",
            "predicted_placebo",
            "predicted_active",
            "predicted_events_averted",
            "observed_events_averted",
            "signed_benefit_error",
            "benefit_at_observed_placebo",
            "benefit_error_from_placebo",
            "residual_benefit_error",
        ],
        rows,
        args.write,
    )


if __name__ == "__main__":
    main()

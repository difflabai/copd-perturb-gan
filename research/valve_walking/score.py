"""Score frozen marginal forecasts separately for each external study and endpoint."""

import argparse

import pandas as pd

from source import HERE, table


def score(write):
    f = pd.read_csv(HERE / "forecasts.csv", dtype={"seed": str})
    o = pd.read_csv(HERE / "external.csv").rename(columns={"arm": "trial_arm"})
    o = o[o.study != "original_reprint"]
    f["trial_arm"] = f.arm.map(lambda arm: "control" if arm == "sham" else "valve")
    s = f.merge(o, on=["outcome", "trial_arm"])
    s["error"] = s.forecast - s.observed
    s["absolute_error"] = s.error.abs()
    table(s, "scores.csv", write)
    keys = ["method", "seed", "updates", "study", "months", "outcome"]
    ctr = s.query("trial_arm=='control'")[keys + ["forecast", "observed"]]
    effect = s.query("trial_arm=='valve'").merge(
        ctr, on=keys, suffixes=("_valve", "_control")
    )
    effect = effect[~effect.outcome.str.endswith("_sd")].copy()
    effect["forecast_difference"] = effect.forecast_valve - effect.forecast_control
    effect["trial_difference"] = effect.observed_valve - effect.observed_control
    effect["absolute_error_difference"] = abs(
        effect.forecast_difference - effect.trial_difference
    )
    table(
        effect[
            [
                *keys,
                "arm",
                "forecast_difference",
                "trial_difference",
                "absolute_error_difference",
            ]
        ],
        "contrasts.csv",
        write,
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    score(cli.parse_args().write)

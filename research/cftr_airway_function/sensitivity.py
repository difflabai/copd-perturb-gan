"""Test how the selected drug changes across measured uncertainty in vehicle current."""

import argparse
import itertools

import numpy as np
import pandas as pd

from forecast import DONORS
from sources import DRUGS, HERE, table


def check(write):
    measured = pd.read_csv(HERE / "measured.csv").set_index(["donor", "drug"])
    baselines = pd.read_csv(HERE / "donors.csv").set_index("donor").baseline_current
    choices = (
        pd.read_csv(HERE / "donor_choices.csv")
        .query("method=='primary' and updates==3000")
        .set_index("donor")
    )
    grid = []
    for donor in DONORS:
        g = measured.loc[donor].loc[list(DRUGS)]
        ref = g.vehicle.iloc[0]
        sem = g.vehicle_sem.iloc[0]
        archives = []
        for seed in [22, 251]:
            with np.load(HERE / "weights" / f"{donor}-primary-{seed}.npz") as f:
                archives.append(f["standard_draws_3000"] * f["sd"] + f["mean"])
        readings = [
            ("within_one_sem", float(s), ref + s * sem) for s in np.linspace(-1, 1, 41)
        ]
        readings.append(("table_s3", np.nan, baselines[donor]))
        for kind, offset, vehicle in readings:
            currents = []
            for draws in archives:
                ix = np.argsort(abs(draws[:, :, 0] - vehicle), axis=1, kind="stable")[
                    :, : draws.shape[1] // 4
                ]
                currents.append(
                    np.take_along_axis(draws[:, :, 1], ix, axis=1).mean(axis=1)
                )
            prediction = np.mean(currents, axis=0)
            pick = DRUGS[np.argmax(prediction)]
            delta = g.at[pick, "current"] - ref
            if kind == "within_one_sem" and offset == 0:
                assert pick == choices.at[donor, "selected"]
            grid.append(
                (
                    donor,
                    kind,
                    offset,
                    vehicle,
                    pick,
                    pick == choices.at[donor, "selected"],
                    delta,
                    g.current.max() - g.at[pick, "current"],
                )
            )
    grid = pd.DataFrame(
        grid,
        columns=[
            "donor",
            "input",
            "sem_offset",
            "vehicle_input",
            "selected",
            "same_as_primary",
            "measured_increment",
            "shortfall",
        ],
    )
    table(grid, "input_sensitivity.csv", write)
    # Across all uniform single-drug choices per donor, how often can equally
    # informative (tied) scores with random labels match the observed mean shortfall?
    # This is a descriptive random-choice reference, not a trial randomization test.
    losses = np.stack(
        [
            (
                measured.loc[d].current.max() - measured.loc[d].loc[list(DRUGS)].current
            ).values
            for d in DONORS
        ]
    )
    possibilities = [
        np.mean([losses[i, c] for i, c in enumerate(combo)])
        for combo in itertools.product(range(len(DRUGS)), repeat=len(DONORS))
    ]
    limit = choices.shortfall.mean()
    table(
        pd.DataFrame(
            [
                {
                    "assignments": len(possibilities),
                    "mean_uniform_shortfall": np.mean(possibilities),
                    "observed_shortfall": limit,
                    "at_least_as_good": sum(v <= limit + 1e-9 for v in possibilities),
                }
            ]
        ),
        "random_choice_reference.csv",
        write,
    )
    print(
        grid.query("input=='within_one_sem'")
        .groupby("donor")
        .same_as_primary.agg(["sum", "size"])
    )
    print(
        grid.query("input=='table_s3'")[["donor", "selected", "shortfall"]].to_string(
            index=False
        )
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    check(p.parse_args().write)

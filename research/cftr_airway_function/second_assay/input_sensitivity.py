"""Re-run the conditional current rule after perturbing its two measured inputs."""

import argparse
from itertools import product

import numpy as np
import pandas as pd
from panel import DONORS, DRUGS, HERE, table
from predict import nearest


def sensitivity(write):
    groups = pd.read_csv(HERE.parent / "measured.csv").set_index(["donor", "drug"])
    results = []
    for donor in DONORS:
        g = groups.loc[donor].loc[list(DRUGS)]
        mu = np.r_[g.vehicle.iloc[0], g.current]
        se = np.r_[g.vehicle_sem.iloc[0], g.current_sem]
        inpairs = []
        for seed in [22, 251]:
            with np.load(HERE / "weights" / f"{donor}-primary-{seed}.npz") as f:
                inpairs.append(
                    (f["draws_3000"].astype(float) * f["sd"] + f["mean"], f["sd"])
                )
        for size in [0, 0.5, 1]:
            # The vehicle has one shift shared by all three effects. Only
            # the first two raw measurements influence which assay is chosen.
            levels = [0] if size == 0 else [-1, 0, 1]
            for v, i in product(levels, repeat=2):
                veh, first = mu[:2] + size * se[:2] * np.array([v, i])
                xi = np.array([veh, first - veh])
                matches = np.vstack(
                    [nearest(raw, xi, sd, [0, 1], 1024) for raw, sd in inpairs]
                )
                gain = np.maximum(0, matches[:, 2:] - max(0, first - veh)).mean(axis=0)
                select = int(gain.argmax() + 2) if gain.max() >= 1 else 0
                choice = ["stop", "ivacaftor", *DRUGS[1:]][select]
                losses = []
                for c, j in product(levels, repeat=2):
                    currents = np.r_[
                        veh, first, mu[2:] + size * se[2:] * np.array([c, j])
                    ]
                    losses.append(currents.max() - currents[[0, 1, select]].max())
                results.append(
                    (
                        donor,
                        size,
                        v,
                        i,
                        veh,
                        first - veh,
                        *gain,
                        choice,
                        min(losses),
                        max(losses),
                    )
                )
    df = pd.DataFrame(
        results,
        columns=[
            "donor",
            "sem_multiplier",
            "vehicle_shift",
            "ivacaftor_shift",
            "vehicle",
            "first_effect",
            "predicted_extra_GLPG1837",
            "predicted_extra_icenticaftor",
            "choice",
            "minimum_shortfall",
            "maximum_shortfall",
        ],
    )
    table(df, "conditional_input_sensitivity.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    sensitivity(p.parse_args().write)

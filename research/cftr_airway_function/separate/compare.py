"""Compare held-out single-drug and two-assay rankings with the original shared fit."""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from score import choices
from sources import DRUGS, HERE, table


def compare(write):
    meas = pd.read_csv(HERE / "measured.csv")
    meas["increment"] = (meas.current - meas.vehicle).round(2)
    out = []
    for label, folder in [("shared", HERE), ("separate", HERE / "separate")]:
        forecast = pd.read_csv(folder / "seed_forecasts.csv")
        for setting, g in forecast.groupby("method"):
            avg = (
                g.groupby(["donor", "updates", "drug"], as_index=False)
                .predicted_increment.mean()
                .assign(seed="ensemble")
            )
            joined = pd.concat([avg, g], ignore_index=True).merge(
                meas, on=["donor", "drug"], validate="many_to_one"
            )
            for (donor, step, seed), group in joined.groupby(
                ["donor", "updates", "seed"], sort=False
            ):
                indexed = group.set_index("drug").loc[list(DRUGS)]
                rank = indexed.predicted_increment.sort_values(
                    ascending=False, kind="stable"
                ).index.tolist()
                c = choices(indexed, rank)
                out.append(
                    dict(
                        network=label,
                        setting=setting,
                        donor=donor,
                        updates=step,
                        seed=seed,
                        runner_up=rank[1],
                        **c,
                        best_measured_drug=indexed.increment.idxmax(),
                        two_assays_find_best=np.isclose(
                            c["best_of_top_two"], c["best"]
                        ),
                        top_predicted_increment=indexed.loc[
                            rank[0], "predicted_increment"
                        ],
                    )
                )
    table(pd.DataFrame(out), "separate/ranking_by_seed.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    compare(p.parse_args().write)

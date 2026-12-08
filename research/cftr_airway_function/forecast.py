"""Freeze drug-by-donor forecasts without reading that donor's drug measurements."""

import argparse
import hashlib

import numpy as np
import pandas as pd

from sources import DRUGS, HERE, table

STEPS = (750, 1500, 3000)
DONORS = ("D4", "D5", "D6", "D7")


def forecasts(write):
    rows = []
    seed_rows = []
    for donor in DONORS:
        src = HERE / f"train_{donor}.csv"
        tr = pd.read_csv(src)
        test = pd.read_csv(HERE / f"input_{donor}.csv").iloc[0]
        assert donor not in set(tr.donor) and donor == test.donor
        estimates = {}
        for drug, g in tr.groupby("drug", sort=False):
            delta = g.current - g.vehicle
            distance = abs(g.vehicle - test.vehicle)
            estimates["training_mean", 0, drug] = delta.mean()
            estimates["nearest_vehicle", 0, drug] = delta[
                distance == distance.min()
            ].mean()
            estimates["zero", 0, drug] = 0.0
        for variant in ("primary", "challenger"):
            per_seed = {key: [] for key in ((s, d) for s in STEPS for d in DRUGS)}
            for seed in (22, 251):
                with np.load(HERE / "weights" / f"{donor}-{variant}-{seed}.npz") as f:
                    assert (
                        str(f["source_sha256"])
                        == hashlib.sha256(src.read_bytes()).hexdigest()
                    )
                    for step in STEPS:
                        draws = f[f"standard_draws_{step}"] * f["sd"] + f["mean"]
                        for drug, arm in zip(DRUGS, draws):
                            near = np.argsort(
                                abs(arm[:, 0] - test.vehicle), kind="stable"
                            )[: len(arm) // 4]
                            delta = arm[near, 1].mean() - test.vehicle
                            per_seed[step, drug].append(delta)
                            seed_rows.append((donor, variant, seed, step, drug, delta))
            estimates.update(
                {(variant, s, d): np.mean(v) for (s, d), v in per_seed.items()}
            )
        for (method, step, drug), delta in estimates.items():
            rows.append((donor, method, step, drug, test.vehicle, delta))
    table(
        pd.DataFrame(
            seed_rows,
            columns=[
                "donor",
                "method",
                "seed",
                "updates",
                "drug",
                "predicted_increment",
            ],
        ),
        "seed_forecasts.csv",
        write,
    )
    out = pd.DataFrame(
        rows,
        columns=[
            "donor",
            "method",
            "updates",
            "drug",
            "vehicle",
            "predicted_increment",
        ],
    )
    out["drug_order"] = out.drug.map({d: i for i, d in enumerate(DRUGS)})
    out = out.sort_values(["donor", "method", "updates", "drug_order"])
    table(out.drop(columns="drug_order"), "forecasts.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    forecasts(p.parse_args().write)

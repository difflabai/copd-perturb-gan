"""Check whether tiny generated diagnosis contrasts give stable airway projections."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from distributions import ROOT, output

# isort: split
from at2_v17 import draws, fold_data, restore, specification
from disarm import ARMS, POST, PRE, cohort, expression
from forecast import gene_vector
from glucold import read
from threadpoolctl import threadpool_limits


def cos(a, b):
    return (a @ b) / (np.linalg.norm(a) * np.linalg.norm(b))


def assess(cache):
    spec = specification()
    vectors = {}
    evidence = []
    for fold in range(3):
        data = fold_data(fold)
        means = []
        for k in (0, 1):
            donor_means = [
                data["pc"][data["donor"] == d].mean(axis=0)
                for d in data["train"]
                if data["y"][data["donor"] == d][0] == k
            ]
            means.append(np.mean(donor_means, axis=0))
        empirical = means[0] - means[1]
        with np.load(f"models/at2/fold{fold}-projection.npz") as p:
            jacobian = p["axes"].T / p["sd"]
            genes = p["genes"]
        for seed in spec["seeds"]:
            model = restore(fold, "primary", seed)
            ds = []
            for offset in (0, 10000):
                control, case = [
                    draws(model, spec, k, 4096, 3900 + seed + offset)
                    .astype(float)
                    .mean(axis=0)
                    for k in (0, 1)
                ]
                ds.append(control - case)
            vectors[fold, seed] = gene_vector(ds[0], jacobian, genes)
            evidence.append(
                {
                    "fold": fold,
                    "seed": seed,
                    "measured_distance": np.linalg.norm(empirical),
                    "generated_distance": np.linalg.norm(ds[0]),
                    "distance_ratio": np.linalg.norm(ds[0]) / np.linalg.norm(empirical),
                    "cosine_to_measured": cos(ds[0], empirical),
                    "cosine_other_draw": cos(ds[0], ds[1]),
                }
            )
    full = pd.concat(vectors, axis=1).fillna(0)
    frozen = pd.read_csv(ROOT / "gene_directions.csv", index_col="gene")
    np.testing.assert_allclose(
        full.mean(axis=1).loc[frozen.index], frozen.primary, atol=1e-8
    )
    other = {}
    for i, label in [(0, "fold"), (1, "seed")]:
        for value in sorted(set(full.columns.get_level_values(i))):
            other[f"omit_{label}_{value}"] = full.loc[
                :, full.columns.get_level_values(i) != value
            ].mean(axis=1)
    w = frozen.join(pd.DataFrame(other))
    pairs = cohort().dropna(subset=[PRE, POST])
    delta, _ = expression(pairs)
    g = w.index.intersection(delta.index)
    disarm = delta.loc[g].T @ (w.loc[g] / np.linalg.norm(w.loc[g], axis=0))
    d = disarm.groupby(pairs.treatment).mean()
    glucold, _ = read(cache, w)
    methods = ["primary", *other]
    status = glucold.groupby("patient").treatment.first()
    visits = glucold.pivot(index="patient", columns="time-point", values=methods)
    change = (visits.xs(6, axis=1, level=1) - visits.xs(0, axis=1, level=1)).dropna()
    groups = status.loc[change.index]
    f = change[groups.isin([1, 3])].mean() - change[groups.eq(0)].mean()
    sensitivity = (
        pd.DataFrame(
            {"DISARM": (d.loc[ARMS[0]] - d.loc[ARMS[1]]).loc[methods], "GLUCOLD": f}
        )
        .rename_axis("direction")
        .reset_index()
    )
    return {
        "diagnosis_separation.csv": pd.DataFrame(evidence),
        "airway_omissions.csv": sensitivity,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    torch.set_num_threads(1)
    with threadpool_limits(1):
        output(assess(args.cache), args.write)
    print(
        "Verified generated contrasts across draw seeds and participant outcomes after model omissions."
    )

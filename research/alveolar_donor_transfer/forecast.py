"""Freeze new v17 perturbation scores before comparing their selected drugs with assay outcomes."""

import argparse

import numpy as np
import pandas as pd
import torch
from distributions import output

# The study module makes the repository analysis scripts importable.
# isort: split
from at2_v17 import draws, fold_data, restore, specification
from expanded_score import cosine, runs
from threadpoolctl import threadpool_limits


def gene_vector(direction, jacobian, genes):
    gene_weights = jacobian @ direction
    return pd.Series(gene_weights / np.linalg.norm(gene_weights), index=genes)


def predictions():
    spec = specification()
    frames = {}
    for stage in ("screen", "repeat", "gate_repeat"):
        panel_file = (
            "data/expanded_compounds.csv"
            if stage == "screen"
            else f"results/expanded/{stage}_panel.csv"
        )
        frames[stage] = runs(pd.read_csv(panel_file).set_index("drug"), stage)
    vectors = pd.concat(frames, names=["stage"]).fillna(0)
    parts = []
    weights = {"empirical": [], **{method: [] for method in spec["variants"]}}
    for fold in range(3):
        data = fold_data(fold)
        with np.load(f"models/at2/fold{fold}-projection.npz") as p:
            x = vectors.reindex(columns=p["genes"], fill_value=0).to_numpy()
            jacobian = p["axes"].T / p["sd"]
            genes = p["genes"]
            proj = (x @ p["axes"].T) / p["sd"]

        by_group = []
        for k in (0, 1):
            donors = [
                d for d in data["train"] if (data["y"][data["donor"] == d] == k).all()
            ]
            by_group.append(
                np.mean(
                    [data["pc"][data["donor"] == d].mean(axis=0) for d in donors],
                    axis=0,
                )
            )
        weights["empirical"].append(
            gene_vector(by_group[0] - by_group[1], jacobian, genes)
        )
        result = pd.DataFrame(
            {
                "overlap": np.count_nonzero(x, axis=1),
                "empirical": cosine(proj, by_group[0] - by_group[1]),
            },
            index=vectors.index,
        )
        for method in spec["variants"]:
            seeds = []
            for seed in spec["seeds"]:
                model = restore(fold, method, seed)
                control, case = [
                    draws(model, spec, k, 4096, 3900 + seed).astype(float).mean(axis=0)
                    for k in (0, 1)
                ]
                seeds.append(cosine(proj, control - case))
                weights[method].append(gene_vector(control - case, jacobian, genes))
            result[method] = np.mean(seeds, axis=0)
        parts.append(result.assign(fold=fold))
    detail = pd.concat(parts).reset_index()
    keys = ["stage", "drug", "donor"]
    assert (
        not detail.duplicated([*keys, "fold"]).any()
        and (detail.groupby(keys).size() == 3).all()
    )
    drugs = (
        detail.groupby(["stage", "drug"])[
            ["primary", "challenger", "empirical", "overlap"]
        ]
        .mean()
        .reset_index()
    )
    return {
        "drug_forecasts.csv": drugs,
        "gene_directions.csv": pd.DataFrame(
            {
                method: pd.concat(vectors, axis=1).fillna(0).mean(axis=1)
                for method, vectors in weights.items()
            }
        )
        .sort_index()
        .rename_axis("gene")
        .reset_index(),
        "drug_forecasts_by_donor.csv": detail.groupby(keys)[
            ["primary", "challenger", "empirical", "overlap"]
        ]
        .mean()
        .reset_index(),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    torch.set_num_threads(1)
    with threadpool_limits(1):
        output(predictions(), p.parse_args().write)
    print("Verified drug forecasts on the initial screen and both repeat panels.")

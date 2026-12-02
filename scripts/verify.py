"""Replay retained models and check donor, signature and prediction identities."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from atlas import PROCESSED
from bulk import read
from sample import sample
from scipy import sparse
from score import reversal, signed_prefix
from train import ARMS, SEEDS, energy, run_folder, unpack_checkpoint


def fev1():
    expr, meta = read()
    predictions = pd.read_csv("results/fev1_predictions.csv").query(
        'arm=="neural_ensemble"'
    )
    assert not predictions.gsm.duplicated().any()
    for fold, test in predictions.groupby("fold"):
        ids = test.gsm.to_list()
        outputs = []
        for seed in SEEDS:
            with np.load(f"models/fev1/fold{fold}-seed{seed}.npz") as model:
                train_ids = set(model["training"])
                assert set(ids).isdisjoint(train_ids) and set(ids).union(
                    train_ids
                ) == set(meta.index)
                x = expr.loc[model["genes"], ids].T.to_numpy()
                pcs = ((x - model["mean"]) / model["sd"] - model["pca_mean"]) @ model[
                    "axes"
                ].T
                clinical = meta.loc[ids, ["age", "male", "packyears"]]
                inputs = (
                    np.column_stack([clinical, pcs]) - model["feature_mean"]
                ) / model["feature_sd"]
                y = (
                    np.tanh(inputs @ model["w1"] + model["b1"]) @ model["w2"]
                    + model["b2"]
                )
                outputs.append((y * model["y_sd"] + model["y_mean"]).ravel())
        np.testing.assert_allclose(np.mean(outputs, axis=0), test.prediction, atol=1e-8)


def generators():
    cells = sparse.load_npz(PROCESSED / "cells.npz")
    cells = cells.multiply(10000 / np.maximum(1, cells.sum(axis=1))).tocsr()
    cells.data = np.log1p(cells.data)
    genes = pd.Index(pd.read_csv(PROCESSED / "genes.csv").gene)
    donors = pd.read_csv(PROCESSED / "cell_donors.csv").donor_id
    baseline = pd.read_csv("results/generator_scores.csv").query('arm=="particle_gan"')
    for fold in range(3):
        with np.load(f"models/at2/fold{fold}-projection.npz") as p:
            panel = genes.get_indexer(p["genes"])
            assert (panel >= 0).all()
            unit = ((cells[:, panel].toarray() - p["center"]) @ p["axes"].T) / p["sd"]
            assert set(donors.iloc[p["selected_rows"]]) == set(p["training"])
            held = baseline[baseline.fold == fold]
            assert set(p["training"]).isdisjoint(held.donor)
        tasks = [
            (Path("models/at2") / f"fold{fold}-seed{{seed}}.pt", 300, held, "legacy")
        ]
        for arm in ARMS:
            folder = run_folder(arm)
            outer = pd.read_csv(Path("results") / folder / "outer_scores.csv")
            matched = outer[
                (outer.fold == fold)
                & (outer.condition == "matched")
                & (outer.selected | outer.terminal)
            ]
            for step, rows in matched.groupby("steps"):
                tasks.append(
                    (
                        Path("models")
                        / folder
                        / f"outer{fold}-seed{{seed}}-step{step}.pt",
                        step,
                        rows,
                        arm,
                    )
                )
        for template, step, rows, arm in tasks:
            for (seed, group), block in rows.groupby(["seed", "group"]):
                path = Path(str(template).format(seed=seed))
                saved_arm, state = unpack_checkpoint(
                    torch.load(path, weights_only=True)
                )
                assert arm == saved_arm and state["completed_steps"] == step
                generated = sample(path, seed, 256, 1200 + seed, int(group))
                for item in block.itertuples():
                    np.testing.assert_allclose(
                        energy(generated, unit[donors == item.donor]),
                        item.energy,
                        rtol=1e-5,
                        atol=1e-6,
                    )


def screen():
    shifts = pd.read_csv("results/disease_signatures.csv.gz", index_col="gene")
    scores = pd.read_csv("results/drug_scores.csv").set_index(["drug", "donor", "seed"])
    assert len(scores) == 48 and scores.index.is_unique
    assert signed_prefix("+A +A -B +PART", False).to_dict() == {"A": 1.0, "B": -1.0}
    assert reversal(pd.Series([2.0], index=["A"]), pd.Series([-1.0], index=["A"])) == (
        1.0,
        1,
    )
    assert reversal(pd.Series([2.0], index=["A"]), pd.Series([-1.0], index=["B"])) == (
        0.0,
        0,
    )
    seen = set()
    for file in Path("results/cellgemma").glob("*.json"):
        run = json.loads(file.read_text())
        for row in run["predictions"]:
            key = (row["drug"], run["config"]["donor"], run["config"]["seed"])
            assert key not in seen
            seen.add(key)
            prefix = signed_prefix(row["text"], row["ended"])
            value, n = reversal(shifts.primary, prefix)
            np.testing.assert_allclose(value, scores.loc[key, "primary"], atol=1e-12)
            assert n == scores.loc[key, "overlap_of_32"] and len(prefix) == 32
    assert seen == set(scores.index)
    ranks = pd.read_csv("results/drug_ranking.csv").set_index("drug")
    np.testing.assert_allclose(
        scores.primary.groupby("drug").mean(), ranks.primary.sort_index()
    )
    print(
        f"Replayed {len(scores)} compound scores, {len(ranks)} compounds, {ranks.passes_pilot_rule.sum()} passed"
    )


if __name__ == "__main__":
    torch.set_num_threads(1)
    screen()
    fev1()
    generators()
    print(
        "Replayed held-out FEV1 estimates and AT2 generator energies from retained weights"
    )

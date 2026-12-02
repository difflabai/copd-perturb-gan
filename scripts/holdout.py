"""Evaluate duration-selected models in the independent six-donor Emphysema Cell Atlas."""

import argparse
import json
from pathlib import Path

import h5py
import numpy as np
import pandas as pd
import torch
from atlas import PROCESSED, RAW, column
from sample import sample
from scipy import sparse
from scipy.spatial.distance import cdist, pdist
from train import ARMS, SEEDS, run_folder


def normalize(cells):
    cells = cells.multiply(10000 / np.maximum(1, cells.sum(axis=1))).tocsr()
    cells.data = np.log1p(cells.data)
    return cells


def atlas_cells():
    with h5py.File(RAW / "atlas-at2.h5ad") as f:
        cells = f["raw/X"]
        counts = sparse.csr_matrix(
            (cells["data"][:], cells["indices"][:], cells["indptr"][:]),
            shape=tuple(cells.attrs["shape"]),
        )
        keep = column(f, "raw/var/feature_type") == "protein_coding"
        genes, idx = np.unique(
            column(f, "raw/var/feature_name")[keep], return_inverse=True
        )
        merge = sparse.csr_matrix(
            (np.ones(len(idx), dtype=np.float32), (np.arange(len(idx)), idx)),
            shape=(len(idx), len(genes)),
        )
        external = normalize((counts[:, keep] @ merge).tocsr())
        donor = column(f, "obs/donor_id")
        status = column(f, "obs/disease") == "pulmonary emphysema"
    return external, genes, donor, status


def main():
    torch.set_num_threads(1)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arm", choices=ARMS, default="native_all")
    parser.add_argument("--cohort", choices=("atlas", "GSE171541"), default="atlas")
    args = parser.parse_args()
    folder = run_folder(args.arm)
    metrics = Path("results") / folder
    selected = json.loads((metrics / "selection.json").read_text())["selected"]
    if args.cohort == "atlas":
        external, genes, donor, status = atlas_cells()
        output = metrics / "external_at2_scores.csv"
    else:
        external = normalize(sparse.load_npz(PROCESSED / "GSE171541_cells.npz"))
        genes = pd.read_csv(PROCESSED / "GSE171541_genes.csv").gene
        cells = pd.read_csv(PROCESSED / "GSE171541_cell_donors.csv")
        donor = cells.donor.to_numpy()
        status = cells.copd.to_numpy()
        output = Path("results/conditional") / f"GSE171541_{args.arm}_scores.csv"
    before = normalize(sparse.load_npz(PROCESSED / "cells.npz"))
    source_genes = pd.Index(pd.read_csv(PROCESSED / "genes.csv").gene)
    train_donor = pd.read_csv(PROCESSED / "cell_donors.csv").donor_id.to_numpy()
    meta = pd.read_csv("results/cohort.csv").set_index("donor")
    y = meta.group.loc[train_donor].eq("COPD").to_numpy()
    repeats = 8 if args.cohort == "GSE171541" else 1
    result = []
    for fold in range(3):
        with np.load(f"models/at2/fold{fold}-projection.npz") as p:
            # A missing platform feature supplies no information. Impute its training mean
            # so its centered contribution to each PC is zero.
            lookup = pd.Index(genes).get_indexer(p["genes"])
            found = lookup >= 0
            frame = np.broadcast_to(
                p["center"], (external.shape[0], len(lookup))
            ).copy()
            frame[:, found] = external[:, lookup[found]].toarray()
            test_pc = ((frame - p["center"]) @ p["axes"].T) / p["sd"]
            train_pc = (
                (
                    before[:, source_genes.get_indexer(p["genes"])].toarray()
                    - p["center"]
                )
                @ p["axes"].T
            ) / p["sd"]
            train = p["training"]
        step = selected[str(fold)]
        for k in (0, 1):
            fit = np.isin(train_donor, train) & (y == k)
            x = train_pc[fit]
            ids = train_donor[fit]
            w = np.array([1 / np.sum(ids == i) for i in ids])
            w /= w.sum()
            self_distance = w @ cdist(x, x) @ w
            draws = {
                (s, repeat): sample(
                    Path("models") / folder / f"outer{fold}-seed{s}-step{step}.pt",
                    s,
                    256,
                    1200 + s + repeat * 10000,
                    k,
                )
                for s in SEEDS
                for repeat in range(repeats)
            }
            for d in np.unique(donor[status == k]):
                observed = test_pc[donor == d]
                observed_self = pdist(observed).mean()
                empirical = (
                    2 * w @ cdist(x, observed).mean(axis=1)
                    - self_distance
                    - observed_self
                )
                for (s, repeat), generated in draws.items():
                    result.append(
                        {
                            "fold": fold,
                            "seed": s,
                            "draw_repeat": repeat,
                            "donor": d,
                            "group": k,
                            "panel_genes_measured": int(found.sum()),
                            "particle_gan": 2 * cdist(generated, observed).mean()
                            - pdist(generated).mean()
                            - observed_self,
                            "empirical": empirical,
                        }
                    )
    result = pd.DataFrame(result)
    assert (
        len(result) == 3 * len(SEEDS) * len(np.unique(donor)) * repeats
        and np.isfinite(result[["empirical", "particle_gan"]]).all().all()
    )
    if repeats > 1:
        result.to_csv(output.with_stem(output.stem + "_draws"), index=False)
    primary = result[result.draw_repeat == 0].drop(columns="draw_repeat")
    primary.to_csv(output, index=False)
    print(primary[["particle_gan", "empirical"]].mean())


if __name__ == "__main__":
    main()

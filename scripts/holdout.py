"""Evaluate duration-selected models in the independent six-donor Emphysema Cell Atlas."""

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
from train import SEEDS, energy


def normalize(cells):
    cells = cells.multiply(10000 / np.maximum(1, cells.sum(axis=1))).tocsr()
    cells.data = np.log1p(cells.data)
    return cells


def main():
    torch.set_num_threads(1)
    selected = json.loads(Path("results/duration/selection.json").read_text())[
        "selected"
    ]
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
    before = normalize(sparse.load_npz(PROCESSED / "cells.npz"))
    source_genes = pd.Index(pd.read_csv(PROCESSED / "genes.csv").gene)
    train_donor = pd.read_csv(PROCESSED / "cell_donors.csv").donor_id.to_numpy()
    meta = pd.read_csv("results/cohort.csv").set_index("donor")
    y = meta.group.loc[train_donor].eq("COPD").to_numpy()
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
                s: sample(
                    f"models/duration/outer{fold}-seed{s}-step{step}.pt",
                    s,
                    256,
                    1200 + s,
                    k,
                )
                for s in SEEDS
            }
            for d in np.unique(donor[status == k]):
                observed = test_pc[donor == d]
                empirical = (
                    2 * w @ cdist(x, observed).mean(axis=1)
                    - self_distance
                    - pdist(observed).mean()
                )
                for s, generated in draws.items():
                    result.append(
                        {
                            "fold": fold,
                            "seed": s,
                            "donor": d,
                            "group": k,
                            "panel_genes_measured": int(found.sum()),
                            "particle_gan": energy(generated, observed),
                            "empirical": empirical,
                        }
                    )
    result = pd.DataFrame(result)
    assert (
        len(result) == 3 * 3 * 6
        and np.isfinite(result[["empirical", "particle_gan"]]).all().all()
    )
    result.to_csv("results/duration/external_at2_scores.csv", index=False)
    print(result[["particle_gan", "empirical"]].mean())


if __name__ == "__main__":
    main()

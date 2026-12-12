"""Recreate the exact three historical training matrices before the label correction."""

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse

from v17 import VERSION, Space

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def expression(folder, prefix=""):
    matrix = sparse.load_npz(folder / (prefix + "cells.npz"))
    scaled = matrix.multiply(10000 / np.maximum(1, matrix.sum(axis=1))).tocsr()
    scaled.data = np.log1p(scaled.data)
    genes = pd.Index(pd.read_csv(folder / (prefix + "genes.csv")).gene)
    cells = pd.read_csv(folder / (prefix + "cell_donors.csv"))
    assert genes.is_unique and scaled.shape == (len(cells), len(genes))
    return scaled, genes, cells


def basis(fold):
    return np.load(ROOT / f"models/at2/fold{fold}-projection.npz")


def spaces(folder, *, check_control=True):
    normalized, genes, cells = expression(folder)
    donors = cells.donor_id.to_numpy(dtype=str)
    meta = pd.read_csv(ROOT / "results/cohort.csv").query("included").set_index("donor")
    assert set(donors) == set(meta.index)
    labels = meta.loc[donors, "group"].eq("COPD").astype(int).to_numpy()
    splits = pd.read_csv(ROOT / "results/generator_splits.csv")
    tested = []
    for fold in range(3):
        split = splits[splits.fold == fold]
        train = np.sort(split.loc[split.role == "train", "donor"].to_numpy(dtype=str))
        test = np.sort(split.loc[split.role == "test", "donor"].to_numpy(dtype=str))
        tested.extend(test)
        with basis(fold) as p:
            np.testing.assert_array_equal(train, p["training"])
            ids, n = np.unique(donors[p["selected_rows"]], return_counts=True)
            np.testing.assert_array_equal(train, ids)
            assert (n == 64).all()
            idx = genes.get_indexer(p["genes"])
            assert min(idx) >= 0
            coord = ((normalized[:, idx].toarray() - p["center"]) @ p["axes"].T) / p[
                "sd"
            ]
            space = Space(
                f"fold{fold}",
                coord.astype(np.float32),
                labels,
                donors,
                train,
                test,
                p["genes"],
                p["axes"].T / p["sd"],
            )
            space.validate()
            idx = np.isin(donors, train)
            h = hashlib.sha256()
            for arr in [space.coord[idx], labels[idx], donors[idx]]:
                h.update(np.ascontiguousarray(arr).tobytes())
            if check_control:
                for seed in (22, 251):
                    with np.load(
                        HERE.parent / "weights" / f"fold{fold}-primary-{seed}.npz",
                        allow_pickle=False,
                    ) as rebuilt:
                        assert rebuilt["training_sha256"].item() == h.hexdigest()
                        assert rebuilt["space_sha256"].item() == space.signature()
                        assert (
                            rebuilt["release"].item() == VERSION
                            and not rebuilt["native"].item()
                            and rebuilt["seed"].item() == seed
                        )
            yield space
    assert sorted(tested) == sorted(set(donors))


def external(folder, space):
    normalized, names, meta = expression(folder, "GSE171541_")
    idx = names.get_indexer(space.genes)
    fold = int(space.name[-1])
    with basis(fold) as p:
        frame = np.broadcast_to(p["center"], (len(meta), len(idx))).copy()
        frame[:, idx >= 0] = normalized[:, idx[idx >= 0]].toarray()
        pc = (frame - p["center"]) @ space.dual
    donor = meta.donor.to_numpy(dtype=str)
    labels = meta.copd.to_numpy(dtype=int)
    assert set(labels) == {0, 1}
    assert meta.groupby("donor").copd.nunique().max() == 1
    return [("GSE171541", pc, labels, donor)]

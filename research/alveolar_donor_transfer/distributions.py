"""Score conditional cell distributions against individual held-out and external donors."""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from scipy import sparse
from scipy.spatial.distance import cdist, pdist
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "scripts"))
from at2_v17 import (
    CHECKPOINTS,
    archive_path,
    draws,
    fold_data,
    restore,
    specification,
    training_hash,
)
from atlas import PROCESSED
from holdout import atlas_cells, normalize


def external_data():
    counts = normalize(sparse.load_npz(PROCESSED / "GSE171541_cells.npz"))
    genes = pd.read_csv(PROCESSED / "GSE171541_genes.csv").gene
    cells = pd.read_csv(PROCESSED / "GSE171541_cell_donors.csv")
    return {
        "atlas": atlas_cells(),
        "GSE171541": (counts, genes, cells.donor.to_numpy(), cells.copd.to_numpy()),
    }


def observed(fold, data, external):
    observed = []

    def add(name, coords, ids, labels, eligible):
        for donor in eligible:
            x = coords[ids == donor]
            (group,) = np.unique(labels[ids == donor])
            assert len(x) > 1
            observed.append((name, donor, int(group), x, pdist(x).mean()))

    add("primary", data["pc"], data["donor"], data["y"], data["test"])
    with np.load(f"models/at2/fold{fold}-projection.npz") as p:
        for name, (counts, genes, donors, status) in external.items():
            idx = pd.Index(genes).get_indexer(p["genes"])
            found = idx >= 0
            frame = np.broadcast_to(p["center"], (len(donors), len(idx))).copy()
            frame[:, found] = counts[:, idx[found]].toarray()
            coords = ((frame - p["center"]) @ p["axes"].T) / p["sd"]
            add(name, coords, donors, status, np.unique(donors))
    return observed


def empirical(data):
    groups = []
    for k in (0, 1):
        use = np.isin(data["donor"], data["train"]) & (data["y"] == k)
        ids = data["donor"][use]
        unique, inverse, counts = np.unique(
            ids, return_inverse=True, return_counts=True
        )
        w = 1 / (counts[inverse] * len(unique))
        groups.append((data["pc"][use], w))
    centres = [w @ x for x, w in groups]
    pooled = (
        np.concatenate([x for x, w in groups]),
        np.concatenate([w / 2 for x, w in groups]),
    )
    for k in (0, 1):
        shift = groups[0][0] + (centres[k] - centres[0])
        for method, (x, w) in [
            ("same_diagnosis", groups[k]),
            ("pooled", pooled),
            ("mean_shift", (shift, groups[0][1])),
        ]:
            yield k, method, x, w, w @ cdist(x, x) @ w


def record_scores(rows, test, fold, method, seed, step, repeat, k, x, w, self_energy):
    for cohort, donor, group, y, yy in test:
        if group == k:
            cross = cdist(x, y).mean(axis=1)
            score = 2 * (cross.mean() if w is None else w @ cross) - self_energy - yy
            rows.append(
                (
                    cohort,
                    donor,
                    group,
                    len(y),
                    fold,
                    method,
                    seed,
                    step,
                    repeat,
                    score,
                )
            )


def evaluate():
    spec = specification()
    ext = external_data()
    rows = []
    for fold in range(3):
        data = fold_data(fold)
        test = observed(fold, data, ext)

        for k, method, x, w, self_energy in empirical(data):
            record_scores(rows, test, fold, method, 0, 3000, 0, k, x, w, self_energy)
        for method in spec["variants"]:
            for seed in spec["seeds"]:
                with np.load(archive_path(fold, method, seed)) as saved:
                    assert saved["training_sha256"] == training_hash(data)
                    np.testing.assert_array_equal(saved["training"], data["train"])
                    model = restore(fold, method, seed)
                    for step in CHECKPOINTS:
                        for k, x in enumerate(saved[f"draws_{step}"]):
                            record_scores(
                                rows,
                                test,
                                fold,
                                method,
                                seed,
                                step,
                                0,
                                k,
                                x,
                                None,
                                pdist(x).mean(),
                            )
                            if step == 3000:
                                np.testing.assert_array_equal(
                                    x, draws(model, spec, k, 512, 8003 + seed)
                                )
                    for repeat in range(1, 4):
                        for k in (0, 1):
                            x = draws(model, spec, k, 512, 8003 + seed + 10000 * repeat)
                            record_scores(
                                rows,
                                test,
                                fold,
                                method,
                                seed,
                                3000,
                                repeat,
                                k,
                                x,
                                None,
                                pdist(x).mean(),
                            )
    df = pd.DataFrame(
        rows,
        columns=[
            "cohort",
            "donor",
            "group",
            "cells",
            "fold",
            "method",
            "seed",
            "step",
            "repeat",
            "energy",
        ],
    )
    assert np.isfinite(df.energy).all() and not df.duplicated(df.columns[:-1]).any()
    final = df.query("step == 3000 and repeat == 0")
    donors = (
        final.groupby(["cohort", "donor", "group", "cells", "method"])
        .energy.mean()
        .unstack()
        .reset_index()
    )
    assert donors.groupby("cohort").size().to_dict() == {
        "GSE171541": 4,
        "atlas": 6,
        "primary": 12,
    }
    summaries = []
    for name, records in [
        ("first_draw", df.query("repeat == 0")),
        ("four_draw_average", df.query("step == 3000")),
    ]:
        means = records.groupby(
            ["cohort", "method", "step", "fold", "group", "donor"]
        ).energy.mean()
        groups = means.groupby(["cohort", "method", "step", "fold", "group"]).mean()
        groupmeans = groups.groupby(["cohort", "method", "step", "group"]).mean()
        allgroups = (
            groupmeans.groupby(["cohort", "method", "step"]).mean().reset_index()
        )
        summaries.append(allgroups.assign(draws=name))
    return {
        "donor_energy.csv": donors,
        "energy_by_fold.csv": df,
        "energy_summary.csv": pd.concat(summaries, ignore_index=True),
    }


def output(tables, write):
    for name, frame in tables.items():
        data = frame.to_csv(index=False, float_format="%.8g")
        path = ROOT / name
        if write:
            path.write_text(data)
        else:
            assert data == path.read_text(), name


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    torch.set_num_threads(1)
    with threadpool_limits(1):
        output(evaluate(), p.parse_args().write)
    print(
        "Verified held-out donor scores, baseline distributions and final-state replay."
    )

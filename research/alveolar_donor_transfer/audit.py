"""Audit training folds, donor sampling, native recipes, archives and historical baselines."""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "scripts"))
from at2_v17 import archive_path, build, check_pypi, fold_data, specification
from atlas import PROCESSED
from duration import batch_stream
from holdout import normalize
from train import project


def audit():
    spec = specification()
    check_pypi(spec)
    recipes = {}
    for method in spec["variants"]:
        r = build(spec, method, 22).trainer.recipe
        recipes[method] = {
            k: getattr(r, k)
            for k in [
                "critic_formulation",
                "prior_regularizer",
                "rhbi_eps",
                "rhbi_rho",
                "rhbi_weight",
            ]
        }
        assert (
            r.critic_formulation == "unified_v17"
            and r.rhbi_eps == spec["variants"][method]["rhbi_eps"]
            and r.rhbi_rho == spec["variants"][method]["rhbi_rho"]
        )
    cells = normalize(sparse.load_npz(PROCESSED / "cells.npz"))
    genes = pd.Index(pd.read_csv(PROCESSED / "genes.csv").gene)
    checks = []
    for fold in range(3):
        data = fold_data(fold)
        rng = np.random.default_rng(500 + fold)
        indices = []
        for donor in data["train"]:
            idx = np.flatnonzero(data["donor"] == donor)
            indices.extend(rng.choice(idx, 64, replace=len(idx) < 64))
        chosen = np.array(indices)
        with np.load(f"models/at2/fold{fold}-projection.npz") as saved:
            np.testing.assert_array_equal(chosen, saved["selected_rows"])
            _, panel, pca, sd = project(cells, chosen)
            np.testing.assert_array_equal(genes[panel], saved["genes"])
            signs = np.sign((pca.components_ * saved["axes"]).sum(axis=1))
            np.testing.assert_allclose(pca.mean_, saved["center"], rtol=1e-5, atol=2e-5)
            np.testing.assert_allclose(
                signs[:, None] * pca.components_, saved["axes"], rtol=5e-3, atol=2e-4
            )
            np.testing.assert_allclose(sd, saved["sd"], rtol=1e-4)
        stream = batch_stream(
            dict(data, pc=np.arange(len(data["pc"]))), 22, "native_all"
        )
        counts = np.zeros(len(data["pc"]), dtype=int)
        for _ in range(spec["updates"]):
            group, rows = next(stream)
            assert (data["y"][rows] == group).all()
            np.add.at(counts, rows, 1)
        train = np.isin(data["donor"], data["train"])
        assert np.all(counts[train] > 0) and np.all(counts[~train] == 0)
        shares = (
            pd.DataFrame(
                {
                    "draws": counts[train],
                    "donor": data["donor"][train],
                    "group": data["y"][train],
                }
            )
            .groupby(["group", "donor"])
            .draws.sum()
        )
        max_deviation = max(
            abs(x / x.sum() - 1 / len(x)).max() for _, x in shares.groupby(level=0)
        )
        assert max_deviation < 0.02
        for seed in spec["seeds"]:
            with (
                np.load(archive_path(fold, "primary", seed)) as a,
                np.load(archive_path(fold, "challenger", seed)) as b,
            ):
                assert set(a.files) == set(b.files)
                for field in a.files:
                    np.testing.assert_array_equal(a[field], b[field])
        checks.append(
            {
                "fold": fold,
                "training_donors": len(data["train"]),
                "training_cells": int(train.sum()),
                "test_cells": int((~train).sum()),
                "largest_donor_sampling_share_deviation": float(max_deviation),
            }
        )
    prev = (
        pd.read_csv("results/conditional/donor_comparisons.csv")
        .query('arm=="native_all" and checkpoint=="selected"')
        .copy()
    )
    prev["cohort"] = prev.cohort.replace(
        {"Primary": "primary", "Emphysema Cell Atlas": "atlas"}
    )
    current = pd.read_csv(ROOT / "donor_energy.csv")
    check = prev.merge(current, on=["cohort", "donor", "group"], validate="one_to_one")
    assert len(check) == len(prev) == len(current) == 22
    error = float(abs(check.empirical - check.same_diagnosis).max())
    assert error < 1e-5
    return {
        "release": spec["release"],
        "recipes": recipes,
        "folds": checks,
        "matched_historical_donors": len(check),
        "max_historical_empirical_difference": error,
    }


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    with threadpool_limits(1):
        data = json.dumps(audit(), indent=2, sort_keys=True) + "\n"
    path = ROOT / "audit.json"
    if args.write:
        path.write_text(data)
    else:
        assert data == path.read_text()
    print(
        "Verified all three projections, all training-cell draws, paired settings and 22 donor baselines."
    )

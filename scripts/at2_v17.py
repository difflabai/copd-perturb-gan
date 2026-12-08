"""Train and replay donor-balanced AT2 models using the shared ALZ Unified v17 specification."""

import hashlib
import json
import os
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from importlib.metadata import version
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from atlas import PROCESSED
from duration import PERMITTED_CPUS, batch_stream
from scipy import sparse
from threadpoolctl import threadpool_limits

REPO = Path(__file__).resolve().parents[1]
SHARED = REPO / "research/replication_priorities/risk_readout"
sys.path.extend([str(REPO), str(SHARED)])
from research.replication_priorities.risk_readout.train import (
    ALZ_SPEC_SHA256,
    SPEC_FILE,
    ConditionalPGAN,
    NormalNoiseManipulator,
    TrainingSettings,
    check_pypi,
    seeded_cpu_rng,
)

ROOT = REPO / "research/alveolar_donor_transfer"
WEIGHTS = ROOT / "weights"
CHECKPOINTS = (750, 1500, 3000)


def specification():
    raw = SPEC_FILE.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == ALZ_SPEC_SHA256
    spec = json.loads(raw)
    if version("particlegan") != spec["release"]:
        raise RuntimeError(f"Install ParticleGAN {spec['release']} to use this model.")
    return spec


def fold_data(fold):
    counts = sparse.load_npz(PROCESSED / "cells.npz")
    normalized = counts.multiply(10000 / np.maximum(1, counts.sum(axis=1))).tocsr()
    normalized.data = np.log1p(normalized.data)
    genes = pd.Index(pd.read_csv(PROCESSED / "genes.csv").gene)
    donors = pd.read_csv(PROCESSED / "cell_donors.csv").donor_id.to_numpy(dtype=str)
    meta = pd.read_csv("results/cohort.csv").query("included").set_index("donor")
    assert set(donors) == set(meta.index) and normalized.shape == (
        len(donors),
        len(genes),
    )
    labels = meta.loc[donors, "group"].eq("COPD").astype(int).to_numpy()
    split = pd.read_csv("results/generator_splits.csv").query("fold == @fold")
    training = np.sort(split.loc[split.role == "train", "donor"].to_numpy(dtype=str))
    test = np.sort(split.loc[split.role == "test", "donor"].to_numpy(dtype=str))
    assert len(training) == 8 and set(test).isdisjoint(training)
    assert set(training) | set(test) == set(donors)
    with (
        threadpool_limits(limits=1, user_api="blas"),
        np.load(REPO / f"models/at2/fold{fold}-projection.npz") as p,
    ):
        np.testing.assert_array_equal(training, p["training"])
        chosen = p["selected_rows"]
        ids, n = np.unique(donors[chosen], return_counts=True)
        np.testing.assert_array_equal(ids, training)
        assert (n == 64).all()
        panel = genes.get_indexer(p["genes"])
        assert min(panel) >= 0
        coords = ((normalized[:, panel].toarray() - p["center"]) @ p["axes"].T) / p[
            "sd"
        ]
    return {
        "pc": coords.astype(np.float32),
        "train": training,
        "test": test,
        "y": labels,
        "donor": donors,
        "pool": [coords[chosen[labels[chosen] == k]] for k in (0, 1)],
    }


def training_hash(data):
    train = np.isin(data["donor"], data["train"])
    h = hashlib.sha256()
    for key in ("pc", "y", "donor"):
        h.update(np.ascontiguousarray(data[key][train]).tobytes())
    return h.hexdigest()


def build(spec, variant, seed):
    settings = spec["variants"][variant].copy()
    lr = settings.pop("lr")
    return ConditionalPGAN(
        8,
        2,
        seed,
        recipe_name=spec["recipe"],
        learning_rate=lr,
        settings=TrainingSettings(**spec["settings"], **settings),
    )


def draws(model, spec, group, count, draw_seed):
    (noise,) = [
        m for m in model.prior.modules() if isinstance(m, NormalNoiseManipulator)
    ]
    original = noise.sigma
    noise.sigma = spec["draw_jitter"]
    try:
        return model.sample(group, count, seed=draw_seed).astype(np.float32)
    finally:
        noise.sigma = original


def archive_path(fold, variant, seed):
    return WEIGHTS / f"fold{fold}-{variant}-{seed}.npz"


def fit(job):
    fold, variant, seed, write = job
    torch.set_num_threads(1)
    spec = specification()
    data = fold_data(fold)
    result = {
        "training": data["train"],
        "training_sha256": np.array(training_hash(data)),
        "formulation_sha256": np.array(ALZ_SPEC_SHA256),
    }
    with seeded_cpu_rng(seed):
        model = build(spec, variant, seed)
        if PERMITTED_CPUS:
            os.sched_setaffinity(0, PERMITTED_CPUS)
        batches = batch_stream(data, seed, "native_all")
        for step in range(1, spec["updates"] + 1):
            group, real = next(batches)
            model._set_cond(group)
            model.trainer.step(torch.from_numpy(real))
            if step in CHECKPOINTS:
                result[f"draws_{step}"] = np.stack(
                    [draws(model, spec, k, 512, 8003 + seed) for k in (0, 1)]
                )
        assert model.trainer.completed_steps == spec["updates"]
        for label, net in [
            ("generator", model.G),
            ("critic", model.D),
            ("prior", model.prior),
        ]:
            for k, v in net.state_dict().items():
                result[f"{label}.{k}"] = (
                    v.detach().cpu().numpy().copy()
                    if torch.is_tensor(v)
                    else np.array(json.dumps(v, sort_keys=True))
                )
    path = archive_path(fold, variant, seed)
    if write:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            dir=path.parent, delete=False, suffix=".part"
        ) as temp:
            try:
                np.savez_compressed(temp, **result)
                temp.close()
                os.replace(temp.name, path)
            finally:
                Path(temp.name).unlink(missing_ok=True)
    else:
        with np.load(path) as stored:
            assert set(result) == set(stored.files)
            for key, value in result.items():
                np.testing.assert_array_equal(stored[key], value)
    print(
        f"fold {fold}, {variant}, seed {seed}: {'saved' if write else 'verified'}",
        flush=True,
    )


def restore(fold, variant, seed):
    spec = specification()
    with seeded_cpu_rng(seed):
        model = build(spec, variant, seed)
    with np.load(archive_path(fold, variant, seed)) as stored:
        assert stored["formulation_sha256"] == ALZ_SPEC_SHA256
        for label, net in [
            ("generator", model.G),
            ("critic", model.D),
            ("prior", model.prior),
        ]:
            state = {}
            for k, v in net.state_dict().items():
                raw = stored[f"{label}.{k}"]
                state[k] = (
                    torch.from_numpy(raw.copy())
                    if torch.is_tensor(v)
                    else json.loads(str(raw))
                )
            net.load_state_dict(state, strict=True)
    return model


def run(workers, verify=False):
    if workers < 1:
        raise ValueError("workers must be positive")
    spec = specification()
    check_pypi(spec)
    jobs = list(product(range(3), spec["variants"], spec["seeds"], [not verify]))
    if workers == 1:
        for job in jobs:
            fit(job)
    else:
        with ProcessPoolExecutor(max_workers=min(len(jobs), workers)) as executor:
            list(executor.map(fit, jobs))

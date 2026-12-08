"""Fit the shared ALZ Unified v17 model by compound on source cell lines only."""

import argparse
import hashlib
import json
import os
import sys
from importlib.metadata import version
from pathlib import Path

import numpy as np
import torch

from signatures import DRUGS, HERE, project, training

sys.path.insert(0, str(HERE.parent / "replication_priorities/risk_readout"))
from train import (
    ALZ_SPEC_SHA256,
    SPEC_FILE,
    ConditionalPGAN,
    NormalNoiseManipulator,
    TrainingSettings,
    check_pypi,
    seeded_cpu_rng,
)

STEPS = (750, 1500, 3000)


def fit(raw, variant, seed, write):
    spec = json.loads(SPEC_FILE.read_text())
    assert hashlib.sha256(SPEC_FILE.read_bytes()).hexdigest() == ALZ_SPEC_SHA256
    assert version("particlegan") == spec["release"] and seed in spec["seeds"]
    check_pypi(spec)
    units = training(raw)
    center, axes, sd, features = project(units)
    labels = np.array([DRUGS.index(k) for k in units.index.get_level_values("drug")])
    assert np.bincount(labels, minlength=len(DRUGS)).min() >= 2
    config = spec["variants"][variant].copy()
    lr = config.pop("lr")
    saved = {
        "axes": axes,
        "center": center,
        "sd": sd,
        "genes": units.columns.to_numpy(dtype=str),
        "drugs": np.array(DRUGS),
        "units": np.array(["/".join(v) for v in units.index]),
    }
    affinity = os.sched_getaffinity(0)
    with seeded_cpu_rng(seed):
        model = ConditionalPGAN(
            4,
            len(DRUGS),
            seed,
            recipe_name=spec["recipe"],
            learning_rate=lr,
            settings=TrainingSettings(**spec["settings"], **config),
        )
        os.sched_setaffinity(0, affinity)

        def capture(step):
            if step not in STEPS:
                return
            (noise,) = (
                m
                for m in model.prior.modules()
                if isinstance(m, NormalNoiseManipulator)
            )
            old = noise.sigma
            noise.sigma = spec["draw_jitter"]
            try:
                draws = np.stack(
                    [model.sample(k, 4096, seed=8003 + seed) for k in range(len(DRUGS))]
                )
                assert draws.shape == (len(DRUGS), 4096, 4) and np.isfinite(draws).all()
                saved[f"pc_{step}"] = draws.mean(axis=1, dtype=float) * sd
            finally:
                noise.sigma = old

        model.fit(
            features, labels, spec["updates"], min_condition_rows=2, after_step=capture
        )
        assert model.trainer.completed_steps == spec["updates"]
        for group, mod in [
            ("generator", model.G),
            ("critic", model.D),
            ("prior", model.prior),
        ]:
            for k, v in mod.state_dict().items():
                saved[f"{group}.{k}"] = (
                    v.detach().cpu().numpy().copy()
                    if torch.is_tensor(v)
                    else np.array(json.dumps(v, sort_keys=True))
                )
    path = HERE / "weights" / f"{variant}-{seed}.npz"
    if write:
        path.parent.mkdir(exist_ok=True)
        np.savez_compressed(path, **saved)
    else:
        with np.load(path) as original:
            assert set(saved) == set(original.files)
            for key, arr in saved.items():
                np.testing.assert_array_equal(original[key], arr)
    print(f"{path.name} {'saved' if write else 'verified'}", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("variant", choices=["primary", "challenger"])
    p.add_argument("seed", type=int)
    p.add_argument("--raw", type=Path, required=True)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    torch.set_num_threads(1)
    fit(args.raw, args.variant, args.seed, args.write)

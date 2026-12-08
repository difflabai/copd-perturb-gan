"""Fit the unchanged ALZ formulation on the other paired participants in this arm."""

import argparse
import hashlib
import json
import os
import sys
from importlib.metadata import version

import numpy as np
import pandas as pd
import torch
from source import HERE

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
COORD = ["sweat_change", "bcss_change"]


def fit(record, setting, seed, write, swap=False):
    assert hashlib.sha256(SPEC_FILE.read_bytes()).hexdigest() == ALZ_SPEC_SHA256
    spec = json.loads(SPEC_FILE.read_bytes())
    assert version("particlegan") == spec["release"] and seed in spec["seeds"]
    check_pypi(spec)
    root = HERE / "swap" if swap else HERE
    p = root / f"train_{record}.csv"
    tr = pd.read_csv(p)
    held = pd.read_csv(root / f"input_{record}.csv").iloc[0]
    assert (
        held.record == record and record not in set(tr.record) and tr.record.is_unique
    )
    raw = tr[COORD].to_numpy()
    mean, sd = raw.mean(axis=0), raw.std(axis=0)
    x = ((raw - mean) / sd)[tr.arm == held.arm]
    assert len(x) >= 2 and sd.min() > 0
    cfg = spec["variants"][setting].copy()
    lr = cfg.pop("lr")
    stored = {
        "mean": mean,
        "sd": sd,
        "source_sha256": np.array(hashlib.sha256(p.read_bytes()).hexdigest()),
        "arm": np.array(held.arm),
    }
    affinity = os.sched_getaffinity(0)
    with seeded_cpu_rng(seed):
        model = ConditionalPGAN(
            2,
            1,
            seed,
            recipe_name=spec["recipe"],
            learning_rate=lr,
            settings=TrainingSettings(**spec["settings"], **cfg),
        )
        os.sched_setaffinity(0, affinity)
        (noise,) = (
            m for m in model.prior.modules() if isinstance(m, NormalNoiseManipulator)
        )

        def capture(step):
            if step in STEPS:
                previous = noise.sigma
                try:
                    noise.sigma = spec["draw_jitter"]
                    draws = model.sample(0, 4096, seed=8003 + seed)
                    assert draws.shape == (4096, 2) and np.isfinite(draws).all()
                    stored[f"draws_{step}"] = draws.astype(np.float32)
                finally:
                    noise.sigma = previous

        model.fit(
            x,
            np.zeros(len(x), dtype=int),
            spec["updates"],
            min_condition_rows=2,
            after_step=capture,
        )
        assert model.trainer.completed_steps == 3000
        for prefix, module in [
            ("generator", model.G),
            ("critic", model.D),
            ("prior", model.prior),
        ]:
            for key, value in module.state_dict().items():
                stored[f"{prefix}.{key}"] = (
                    value.detach().cpu().numpy().copy()
                    if torch.is_tensor(value)
                    else np.array(json.dumps(value, sort_keys=True))
                )
    path = root / "weights" / f"{record}-{setting}-{seed}.npz"
    if write:
        path.parent.mkdir(exist_ok=True)
        np.savez_compressed(path, **stored)
    else:
        with np.load(path) as saved:
            assert set(stored) == set(saved.files)
            for key, val in stored.items():
                np.testing.assert_array_equal(saved[key], val)
    print(path.name, "saved" if write else "verified", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("record", type=int, choices=range(1, 10))
    p.add_argument("setting", choices=["primary", "challenger"])
    p.add_argument("seed", type=int, choices=[22, 251])
    p.add_argument("--write", action="store_true")
    p.add_argument("--swap", action="store_true")
    a = p.parse_args()
    torch.set_num_threads(1)
    fit(a.record, a.setting, a.seed, a.write, a.swap)

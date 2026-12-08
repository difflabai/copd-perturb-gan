"""Fit the ALZ conditional model on stimulated airway currents in the other donors."""

import argparse
import hashlib
import json
import os
import sys
from importlib.metadata import version

import numpy as np
import pandas as pd
import torch
from sources import DRUGS, HERE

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


def fit(donor, variant, seed, write, arm=None):
    spec = json.loads(SPEC_FILE.read_text())
    assert hashlib.sha256(SPEC_FILE.read_bytes()).hexdigest() == ALZ_SPEC_SHA256
    assert version("particlegan") == spec["release"] and seed in spec["seeds"]
    check_pypi(spec)
    source = HERE / f"train_{donor}.csv"
    df = pd.read_csv(source).dropna()
    assert donor not in set(df.donor)
    labels = df.drug.map({drug: i for i, drug in enumerate(DRUGS)}).to_numpy()
    raw = df[["vehicle", "current"]].to_numpy()
    mean = raw.mean(axis=0)
    sd = raw.std(axis=0)
    assert min(sd) > 0 and min(np.bincount(labels, minlength=len(DRUGS))) >= 2
    n_conditions = len(DRUGS)
    if arm is not None:
        raw = raw[labels == DRUGS.index(arm)]
        labels = np.zeros(len(raw), dtype=int)
        n_conditions = 1
    cfg = spec["variants"][variant].copy()
    lr = cfg.pop("lr")
    stored = {
        "source_sha256": np.array(hashlib.sha256(source.read_bytes()).hexdigest()),
        "mean": mean,
        "sd": sd,
    }
    affinity = os.sched_getaffinity(0)
    with seeded_cpu_rng(seed):
        model = ConditionalPGAN(
            2,
            n_conditions,
            seed,
            recipe_name=spec["recipe"],
            learning_rate=lr,
            settings=TrainingSettings(**spec["settings"], **cfg),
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
                    [
                        model.sample(k, 4096, seed=8003 + seed)
                        for k in range(n_conditions)
                    ]
                )
                assert (
                    draws.shape == (n_conditions, 4096, 2) and np.isfinite(draws).all()
                )
                stored[f"standard_draws_{step}"] = draws
            finally:
                noise.sigma = old

        model.fit(
            (raw - mean) / sd,
            labels,
            spec["updates"],
            min_condition_rows=2,
            after_step=capture,
        )
        assert model.trainer.completed_steps == spec["updates"]
        for net, module in [
            ("generator", model.G),
            ("critic", model.D),
            ("prior", model.prior),
        ]:
            for k, v in module.state_dict().items():
                stored[f"{net}.{k}"] = (
                    v.detach().cpu().numpy().copy()
                    if torch.is_tensor(v)
                    else np.array(json.dumps(v, sort_keys=True))
                )
    path = HERE / "weights" / f"{donor}-{variant}-{seed}.npz"
    if arm is not None:
        path = HERE / "separate" / "weights" / arm / path.name
        stored["arm"] = np.array(arm)
    if write:
        path.parent.mkdir(exist_ok=True, parents=True)
        np.savez_compressed(path, **stored)
    else:
        with np.load(path) as orig:
            assert set(stored) == set(orig.files)
            for k, v in stored.items():
                np.testing.assert_array_equal(orig[k], v)
    print(path.name, "saved" if write else "verified", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("donor", choices=["D4", "D5", "D6", "D7"])
    p.add_argument("variant", choices=["primary", "challenger"])
    p.add_argument("seed", type=int, choices=[22, 251])
    p.add_argument(
        "--arm",
        choices=DRUGS,
        help="Fit one treatment arm with pooled training preprocessing",
    )
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    torch.set_num_threads(1)
    fit(a.donor, a.variant, a.seed, a.write, a.arm)

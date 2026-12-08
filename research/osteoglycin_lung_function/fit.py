"""Train the shared ALZ models on donor FEV1 within source OGN quartiles."""

import argparse
import hashlib
import json
import os
import sys
from importlib.metadata import version

import numpy as np
import pandas as pd
import torch

from inputs import HERE, digest, save_csv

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


def fit(variant, seed, write):
    spec = json.loads(SPEC_FILE.read_text())
    assert hashlib.sha256(SPEC_FILE.read_bytes()).hexdigest() == ALZ_SPEC_SHA256
    assert version("particlegan") == spec["release"]
    check_pypi(spec)
    data = pd.read_csv(HERE / "development.csv")
    y = data.fev1.to_numpy()
    quartile = data.quartile.to_numpy()
    mean, sd = y.mean(), y.std()
    config = spec["variants"][variant].copy()
    lr = config.pop("lr")
    settings = TrainingSettings(**spec["settings"], **config)
    saved = {
        "source_sha256": np.array(digest(HERE / "development.csv")),
        "mean": mean,
        "sd": sd,
    }
    affinity = os.sched_getaffinity(0)
    with seeded_cpu_rng(seed):
        model = ConditionalPGAN(
            1, 4, seed, recipe_name=spec["recipe"], learning_rate=lr, settings=settings
        )
        os.sched_setaffinity(0, affinity)

        def capture(step):
            if step not in (750, 1500, spec["updates"]):
                return
            (noise,) = [
                m
                for m in model.prior.modules()
                if isinstance(m, NormalNoiseManipulator)
            ]
            old = noise.sigma
            noise.sigma = spec["draw_jitter"]
            try:
                draws = np.stack(
                    [model.sample(q, 4096, seed=8003 + seed)[:, 0] for q in range(4)]
                )
                assert np.isfinite(draws).all()
                saved[f"forecast_{step}"] = draws.astype(float).mean(axis=1) * sd + mean
                if step == spec["updates"]:
                    saved["final_draws"] = draws
            finally:
                noise.sigma = old

        model.fit(
            ((y - mean) / sd)[:, None],
            quartile,
            spec["updates"],
            min_condition_rows=2,
            after_step=capture,
        )
        assert model.trainer.completed_steps == spec["updates"]
        for name, network in (
            ("generator", model.G),
            ("critic", model.D),
            ("prior", model.prior),
        ):
            for key, value in network.state_dict().items():
                saved[f"{name}.{key}"] = (
                    value.detach().cpu().numpy().copy()
                    if torch.is_tensor(value)
                    else np.array(json.dumps(value, sort_keys=True))
                )
    directory = HERE / "weights"
    path = directory / f"{variant}-{seed}.npz"
    if write:
        directory.mkdir(exist_ok=True)
        np.savez_compressed(path, **saved)
    else:
        with np.load(path) as previous:
            assert set(previous.files) == set(saved)
            for k, v in saved.items():
                np.testing.assert_array_equal(previous[k], v)
    print(path.name, "saved" if write else "verified", flush=True)


def freeze(write):
    source = pd.read_csv(HERE / "development.csv")
    groups = np.arange(4)
    slope, intercept = np.polyfit(source.quartile, source.fev1, 1)
    values = {
        "source_mean": np.repeat(source.fev1.mean(), 4),
        "source_quartiles": source.groupby("quartile").fev1.mean().to_numpy(),
        "source_line": intercept + slope * groups,
    }
    rows = []
    for variant in ("primary", "challenger"):
        for step in (750, 1500, 3000):
            pair = []
            for seed in (22, 251):
                with np.load(HERE / "weights" / f"{variant}-{seed}.npz") as state:
                    pair.append(state[f"forecast_{step}"])
                rows.extend((variant, seed, step, q, x) for q, x in enumerate(pair[-1]))
            if step == 3000:
                values[variant] = np.mean(pair, axis=0)
    save_csv(
        pd.DataFrame(rows, columns=["variant", "seed", "updates", "quartile", "fev1"]),
        "learning.csv",
        write,
    )
    save_csv(pd.DataFrame(values).assign(quartile=groups), "forecasts.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("which", choices=["primary", "challenger", "freeze"])
    p.add_argument("seed", nargs="?", type=int, choices=(22, 251))
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    torch.set_num_threads(1)
    if a.which == "freeze":
        freeze(a.write)
    else:
        assert a.seed is not None
        fit(a.which, a.seed, a.write)

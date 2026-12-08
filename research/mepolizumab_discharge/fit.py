"""Fit two ALZ settings on interval-specific first-exacerbation hazards in two maintenance trials."""

import argparse
import hashlib
import json
import os
import sys
from importlib.metadata import version

import numpy as np
import torch

from source import ARM, ROOT, WEEKS, read

sys.path.insert(0, str(ROOT.parent / "replication_priorities/risk_readout"))
from train import (
    ALZ_SPEC_SHA256,
    SPEC_FILE,
    ConditionalPGAN,
    NormalNoiseManipulator,
    TrainingSettings,
    check_pypi,
    seeded_cpu_rng,
)


def run(variant, seed, write):
    spec = json.loads(SPEC_FILE.read_text())
    assert hashlib.sha256(SPEC_FILE.read_bytes()).hexdigest() == ALZ_SPEC_SHA256
    assert version("particlegan") == spec["release"]
    check_pypi(spec)
    rows = read("development.csv")
    groups = []
    inputs = []
    for study in ("metrex", "metreo"):
        for i, arm in enumerate(ARM):
            records = [r for r in rows if r["study"] == study and r["arm"] == arm]
            weeks = np.array([int(r["week"]) for r in records])
            assert np.array_equal(weeks, WEEKS)
            risk = np.array([float(r["risk"]) for r in records])
            increments = (
                np.diff(-np.log1p(-risk), prepend=0) / np.diff(weeks, prepend=0) * 8
            )
            assert (increments >= 0).all()
            groups.extend([i] * len(weeks))
            inputs.extend(increments)
    values = np.array(inputs)
    labels = np.array(groups)
    mean, sd = values.mean(), values.std()
    x = ((values - mean) / sd)[:, None]
    args = spec["variants"][variant].copy()
    lr = args.pop("lr")
    settings = TrainingSettings(**spec["settings"], **args)
    saved = {
        "mean": mean,
        "sd": sd,
        "eight_week_hazards": values,
        "arm_indices": labels,
        "training_csv_sha256": np.array(
            hashlib.sha256((ROOT / "development.csv").read_bytes()).hexdigest()
        ),
    }
    affinity = os.sched_getaffinity(0)
    with seeded_cpu_rng(seed):
        model = ConditionalPGAN(
            1, 2, seed, recipe_name=spec["recipe"], learning_rate=lr, settings=settings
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
                for repeat in (0, 1):
                    draws = np.stack(
                        [
                            model.sample(i, 4096, seed=8003 + seed + repeat * 10000)[
                                :, 0
                            ]
                            for i in range(2)
                        ]
                    )
                    hazards = np.maximum(0, draws.astype(float) * sd + mean)
                    assert np.isfinite(hazards).all()
                    saved[f"increment_{step}_{repeat}"] = hazards.mean(axis=1)
                    if step == spec["updates"] and repeat == 0:
                        saved["draws"] = draws
            finally:
                noise.sigma = old

        model.fit(x, labels, spec["updates"], min_condition_rows=2, after_step=capture)
        assert model.trainer.completed_steps == spec["updates"]
        for name, net in [
            ("generator", model.G),
            ("critic", model.D),
            ("prior", model.prior),
        ]:
            for k, v in net.state_dict().items():
                saved[f"{name}.{k}"] = (
                    v.detach().cpu().numpy().copy()
                    if torch.is_tensor(v)
                    else np.array(json.dumps(v, sort_keys=True))
                )
    path = ROOT / "weights" / f"{variant}-{seed}.npz"
    if write:
        path.parent.mkdir(exist_ok=True)
        np.savez_compressed(path, **saved)
    else:
        with np.load(path) as stored:
            assert set(stored.files) == set(saved)
            for k, v in saved.items():
                np.testing.assert_array_equal(stored[k], v)
    print(path.name, "saved" if write else "verified", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("variant", choices=("primary", "challenger"))
    p.add_argument("seed", type=int, choices=(22, 251))
    p.add_argument("--write", action="store_true")
    torch.set_num_threads(1)
    run(**vars(p.parse_args()))

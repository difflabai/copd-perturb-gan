"""Restore each archived generator and particle prior, then run inference without fitting."""

import argparse
import hashlib
import json
import os
import sys
from importlib.metadata import version

import numpy as np
import pandas as pd
import torch

from source import HEALTHY, HERE, SOURCES, csv_file

sys.path.insert(0, str(HERE.parent / "replication_priorities" / "risk_readout"))
from train import (
    ALZ_SPEC_SHA256,
    SPEC_FILE,
    ConditionalPGAN,
    NormalNoiseManipulator,
    TrainingSettings,
    seeded_cpu_rng,
)


def infer(source, setting, seed, spec):
    config = spec["variants"][setting].copy()
    lr = config.pop("lr")
    cpus = os.sched_getaffinity(0)
    with (
        np.load(HERE / "weights" / f"{source}-{setting}-{seed}.npz") as weights,
        seeded_cpu_rng(seed),
    ):
        model = ConditionalPGAN(
            1,
            1,
            seed,
            recipe_name=spec["recipe"],
            learning_rate=lr,
            settings=TrainingSettings(**spec["settings"], **config),
        )
        os.sched_setaffinity(0, cpus)
        for prefix, module in [
            ("generator", model.G),
            ("critic", model.D),
            ("prior", model.prior),
        ]:
            state = {}
            for key in module.state_dict():
                array = weights[f"{prefix}.{key}"]
                state[key] = (
                    json.loads(array.item())
                    if key.endswith("_extra_state")
                    else torch.from_numpy(array)
                )
            module.load_state_dict(state, strict=True)
        (noise,) = (
            m for m in model.prior.modules() if isinstance(m, NormalNoiseManipulator)
        )
        noise.sigma = spec["draw_jitter"]
        prior_draws = model.sample(0, 4096, seed=8003 + seed)
        np.testing.assert_array_equal(
            prior_draws.astype(np.float32), weights["draws_3000"]
        )
        # A separate sampling seed assesses numerical Monte Carlo variation only.
        new = (
            model.sample(0, 4096, seed=9003 + seed)[:, 0] * weights["sd"][0]
            + weights["mean"][0]
        )
        return {
            "source": source,
            "setting": setting,
            "seed": seed,
            "sampling_seed": 9003 + seed,
            "count": len(new),
            "mean": new.mean(),
            "median": np.median(new),
            "low_share": np.mean(new <= HEALTHY / 2) if source == "basal" else np.nan,
        }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    torch.set_num_threads(1)
    spec = json.loads(SPEC_FILE.read_bytes())
    assert hashlib.sha256(SPEC_FILE.read_bytes()).hexdigest() == ALZ_SPEC_SHA256
    assert version("particlegan") == spec["release"]
    rows = [
        infer(src, setting, seed, spec)
        for src in SOURCES
        for setting in spec["variants"]
        for seed in spec["seeds"]
    ]
    csv_file(pd.DataFrame(rows), "inference_replay.csv", args.write)

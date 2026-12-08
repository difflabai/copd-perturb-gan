"""Reload the four trained models and repeat the prediction with new latent samples."""

import argparse
import json
import os
import sys

import numpy as np
import pandas as pd
import torch

from fit import SPEC_FILE, projection
from forecast import conditional
from registry import ENDPOINTS, HERE, table

sys.path.insert(0, str(HERE.parent / "replication_priorities" / "risk_readout"))
from train import (
    ConditionalPGAN,
    NormalNoiseManipulator,
    TrainingSettings,
    seeded_cpu_rng,
)


def infer(setting, seed, spec):
    cfg = spec["variants"][setting].copy()
    lr = cfg.pop("lr")
    cpus = os.sched_getaffinity(0)
    with (
        np.load(HERE / "weights" / f"dose-{setting}-{seed}.npz") as w,
        seeded_cpu_rng(seed),
    ):
        model = ConditionalPGAN(
            len(w["mean"]),
            1,
            seed,
            recipe_name=spec["recipe"],
            learning_rate=lr,
            settings=TrainingSettings(**spec["settings"], **cfg),
        )
        os.sched_setaffinity(0, cpus)
        for prefix, module in [
            ("generator", model.G),
            ("critic", model.D),
            ("prior", model.prior),
        ]:
            state = {}
            for key in module.state_dict():
                arr = w[f"{prefix}.{key}"]
                state[key] = (
                    json.loads(arr.item())
                    if key.endswith("_extra_state")
                    else torch.from_numpy(arr)
                )
            module.load_state_dict(state, strict=True)
        (noise,) = (
            m for m in model.prior.modules() if isinstance(m, NormalNoiseManipulator)
        )
        noise.sigma = spec["draw_jitter"]
        draws = model.sample(0, 4096, seed=8003 + seed)
        np.testing.assert_array_equal(draws.astype(np.float32), w["draws_3000"])
        np.testing.assert_allclose(
            w["mean"], projection()[0].mean(axis=0), rtol=0, atol=0
        )
        fresh = model.sample(0, 4096, seed=9003 + seed)
        point, low, high = conditional(fresh, w["mean"], w["sd"])
        return dict(
            setting=setting,
            seed=seed,
            sample_seed=9003 + seed,
            min_dose=low,
            max_dose=high,
            **dict(zip(ENDPOINTS, point)),
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    torch.set_num_threads(1)
    spec = json.loads(SPEC_FILE.read_bytes())
    table(
        pd.DataFrame(
            [infer(v, s, spec) for v in spec["variants"] for s in spec["seeds"]]
        ),
        "inference_replay.csv",
        a.write,
    )

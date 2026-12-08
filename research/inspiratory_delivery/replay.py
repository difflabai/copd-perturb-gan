"""Restore all saved models, regenerate final draws and repeat inference with fresh noise."""

import argparse
import json
import os

import numpy as np
import pandas as pd
import torch

from fit import SPEC_FILE
from forecast import metrics, readout, weights
from source import ARMS, HERE, table

# fit registers the shared training module.
# isort: split
from train import (
    ConditionalPGAN,
    NormalNoiseManipulator,
    TrainingSettings,
    seeded_cpu_rng,
)


def replay(write):
    spec = json.loads(SPEC_FILE.read_bytes())
    expected = pd.read_csv(HERE / "forecasts.csv")
    cpu = os.sched_getaffinity(0)
    rows = []
    for setting in spec["variants"]:
        results = {}
        for arm in ARMS:
            grids = [[], []]
            for seed in spec["seeds"]:
                with (
                    np.load(HERE / "weights" / f"{arm}-{setting}-{seed}.npz") as a,
                    seeded_cpu_rng(seed),
                ):
                    cfg = spec["variants"][setting].copy()
                    lr = cfg.pop("lr")
                    model = ConditionalPGAN(
                        3,
                        1,
                        seed,
                        learning_rate=lr,
                        recipe_name=spec["recipe"],
                        settings=TrainingSettings(**spec["settings"], **cfg),
                    )
                    os.sched_setaffinity(0, cpu)
                    for name, module in [
                        ("generator", model.G),
                        ("critic", model.D),
                        ("prior", model.prior),
                    ]:
                        state = {}
                        for key, default in module.state_dict().items():
                            v = a[f"{name}.{key}"]
                            state[key] = (
                                torch.from_numpy(v.copy())
                                if torch.is_tensor(default)
                                else json.loads(v.item())
                            )
                        module.load_state_dict(state)
                    (noise,) = (
                        m
                        for m in model.prior.modules()
                        if isinstance(m, NormalNoiseManipulator)
                    )
                    noise.sigma = spec["draw_jitter"]
                    for k, s in enumerate((8003, 9003)):
                        draws = model.sample(0, 4096, seed=s + seed).astype(np.float32)
                        if k == 0:
                            np.testing.assert_array_equal(draws, a["draws_3000"])
                        else:
                            assert not np.array_equal(draws, a["draws_3000"])
                        grids[k].append(readout(draws, a["mean"], a["sd"]))
            results[arm] = [
                np.array(metrics(np.mean(g, axis=0))) @ weights(0.75) for g in grids
            ]
        for j, metric in enumerate(("mean_ml", "response")):
            archived = expected[
                (expected.method == f"{setting}_3000")
                & (expected.metric == metric)
                & (expected.last_bin_fraction == 0.75)
            ].iloc[0]
            for i, label in enumerate(("original", "fresh")):
                values = [results[a][i][j] for a in ARMS]
                if i == 0:
                    np.testing.assert_allclose(
                        values, [archived[a] for a in ARMS], rtol=1e-9
                    )
                rows.append(
                    {
                        "setting": setting,
                        "metric": metric,
                        "sample": label,
                        **dict(zip(ARMS, values, strict=True)),
                        "difference": values[1] - values[0],
                    }
                )
    table(pd.DataFrame(rows), "replay.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    torch.set_num_threads(1)
    replay(p.parse_args().write)

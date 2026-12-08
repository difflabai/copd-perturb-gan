"""Restore all generators and compare original and fresh patient-level estimates."""

import argparse
import json
import os

import numpy as np
import pandas as pd
import torch
from fit_targets import SPEC_FILE
from forecast import allocate, readout
from source import HERE, design, save
from train import (
    ConditionalPGAN,
    NormalNoiseManipulator,
    TrainingSettings,
    seeded_cpu_rng,
)


def replay(write):
    spec = json.loads(SPEC_FILE.read_bytes())
    cpus = os.sched_getaffinity(0)
    d = design()
    frozen = pd.read_csv(HERE / "forecasts.csv")
    rows = []
    for variant in spec["variants"]:
        predictions = [
            pd.DataFrame(index=d.index, columns=["mean", "risk"], dtype=float)
            for _ in range(2)
        ]
        for fold in range(4):
            held = d[d.fold == fold]
            x = held[["steps_pre", "gap"]].to_numpy(float)
            sets = [[], []]
            for seed in spec["seeds"]:
                with (
                    np.load(HERE / "weights" / f"fold{fold}-{variant}-{seed}.npz") as a,
                    seeded_cpu_rng(seed),
                ):
                    cfg = spec["variants"][variant].copy()
                    lr = cfg.pop("lr")
                    model = ConditionalPGAN(
                        3,
                        1,
                        seed,
                        learning_rate=lr,
                        recipe_name=spec["recipe"],
                        settings=TrainingSettings(**spec["settings"], **cfg),
                    )
                    os.sched_setaffinity(0, cpus)
                    for name, module in [
                        ("generator", model.G),
                        ("critic", model.D),
                        ("prior", model.prior),
                    ]:
                        state = {}
                        for key, default in module.state_dict().items():
                            val = a[f"{name}.{key}"]
                            state[key] = (
                                torch.from_numpy(val.copy())
                                if torch.is_tensor(default)
                                else json.loads(val.item())
                            )
                        module.load_state_dict(state)
                    (noise,) = (
                        m
                        for m in model.prior.modules()
                        if isinstance(m, NormalNoiseManipulator)
                    )
                    noise.sigma = spec["draw_jitter"]
                    for j, base in enumerate([8003, 9003]):
                        draw = model.sample(0, 4096, seed=base + seed).astype(
                            np.float32
                        )
                        if j == 0:
                            np.testing.assert_array_equal(draw, a["draws_3000"])
                        else:
                            assert not np.array_equal(draw, a["draws_3000"])
                        sets[j].append(readout(a, draw, x))
            for pred, vals in zip(predictions, sets, strict=True):
                pred.loc[held.index, :] = np.mean(vals, axis=0)
        orig, fresh = predictions
        f = frozen[frozen.method == f"{variant}_3000"].set_index("id").loc[d.index]
        np.testing.assert_allclose(orig, f[["predicted_gain", "risk"]], rtol=1e-9)
        w0, w1 = [allocate(t.risk, len(d) // 3) for t in predictions]
        np.testing.assert_allclose(w0, f.review)
        rows.append(
            {
                "variant": variant,
                "mean_abs_risk_shift": abs(fresh.risk - orig.risk).mean(),
                "slots_exchanged": abs(w1 - w0).sum() / 2,
                "fresh_found": w1 @ (d.gain < 600),
                "fresh_change_mae": abs(fresh["mean"] - d.gain).mean(),
            }
        )
    save(pd.DataFrame(rows), "fresh_inference.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    torch.set_num_threads(1)
    replay(p.parse_args().write)

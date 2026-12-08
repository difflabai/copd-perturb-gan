"""Restore final generators, replay individual predictions, then sample fresh noise."""

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from forecast_walks import allocate, generated
from walk_data import FEATURES, HERE, people, save

sys.path.insert(0, str(HERE.parent / "replication_priorities" / "risk_readout"))
from train import (
    SPEC_FILE,
    ConditionalPGAN,
    NormalNoiseManipulator,
    TrainingSettings,
    seeded_cpu_rng,
)


def draws(a, spec, variant, seed):
    cfg = spec["variants"][variant].copy()
    lr = cfg.pop("lr")
    affinity = os.sched_getaffinity(0)
    with seeded_cpu_rng(seed):
        try:
            model = ConditionalPGAN(
                len(a["mean"]),
                1,
                seed,
                recipe_name=spec["recipe"],
                learning_rate=lr,
                settings=TrainingSettings(**spec["settings"], **cfg),
            )
        finally:
            os.sched_setaffinity(0, affinity)
        for prefix, mod in [
            ("generator", model.G),
            ("critic", model.D),
            ("prior", model.prior),
        ]:
            state = {}
            for k, v in mod.state_dict().items():
                w = a[f"{prefix}.{k}"]
                state[k] = (
                    torch.from_numpy(w.copy())
                    if torch.is_tensor(v)
                    else json.loads(w.item())
                )
            mod.load_state_dict(state)
        (noise,) = (
            m for m in model.prior.modules() if isinstance(m, NormalNoiseManipulator)
        )
        noise.sigma = spec["draw_jitter"]
        old, new = [
            model.sample(0, 4096, seed=s + seed).astype(np.float32)
            for s in [8003, 9003]
        ]
        np.testing.assert_array_equal(old, a["draws_3000"])
        assert not np.array_equal(old, new)
        return old, new


def replay(cache, write):
    torch.set_num_threads(1)
    spec = json.loads(SPEC_FILE.read_bytes())
    d = people(cache)
    f = pd.read_csv(HERE / "forecasts.csv")
    out = []
    for variant in spec["variants"]:
        rows = []
        for fold in range(4):
            held = d[(d.fold == fold) | (d.oxygen == 1)]
            x = held[FEATURES].to_numpy(float)
            perseed = []
            for seed in spec["seeds"]:
                with np.load(
                    HERE / "weights" / f"fold{fold}-{variant}-{seed}.npz"
                ) as a:
                    perseed.append(
                        [
                            generated(a, draw, x)
                            for draw in draws(a, spec, variant, seed)
                        ]
                    )
            old, new = np.mean(perseed, axis=0)
            rows.append(
                pd.DataFrame(
                    np.column_stack([old, new]),
                    columns=["nadir", "risk", "fresh_nadir", "fresh_risk"],
                    index=held.index,
                )
            )
        all_preds = pd.concat(rows).groupby(level=0).mean()
        for oxygen, g in d.groupby("oxygen"):
            pred = all_preds.loc[g.index]
            archived = (
                f[(f.method == f"{variant}_3000") & (f.oxygen == oxygen)]
                .set_index("id")
                .loc[g.index]
            )
            np.testing.assert_allclose(
                archived[["pred_nadir", "risk"]],
                pred[["nadir", "risk"]],
                atol=1e-9,
                rtol=0,
            )
            new = allocate(pred.fresh_risk, len(g) // 2)
            np.testing.assert_allclose(
                allocate(pred.risk, len(g) // 2), archived.review
            )
            out.append(
                {
                    "variant": variant,
                    "oxygen": oxygen,
                    "risk_mean_abs_change": abs(pred.risk - pred.fresh_risk).mean(),
                    "reviews_exchanged": abs(archived.review - new).sum() / 2,
                    "fresh_low_found": new @ (g.second_nadir <= 88),
                    "fresh_nadir_mae": abs(pred.fresh_nadir - g.second_nadir).mean(),
                }
            )
    save(pd.DataFrame(out), "fresh_inference.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    replay(a.cache, a.write)

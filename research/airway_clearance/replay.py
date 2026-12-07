"""Replay every final cough-score draw from the saved generator and prior."""

import json

import numpy as np
import torch
from fit import (
    N_GROUPS,
    ROOT,
    SPEC_FILE,
    ConditionalPGAN,
    NormalNoiseManipulator,
    TrainingSettings,
    seeded_cpu_rng,
)


def verify(fold, variant, seed, spec):
    conf = spec["variants"][variant].copy()
    lr = conf.pop("lr")
    with (
        seeded_cpu_rng(seed),
        np.load(ROOT / "weights" / f"fold{fold}-{variant}-{seed}.npz") as w,
    ):
        model = ConditionalPGAN(
            1,
            N_GROUPS,
            seed,
            recipe_name=spec["recipe"],
            learning_rate=lr,
            settings=TrainingSettings(**spec["settings"], **conf),
        )
        for label, net in [
            ("generator", model.G),
            ("critic", model.D),
            ("prior", model.prior),
        ]:
            state = {}
            for key, current in net.state_dict().items():
                raw = w[f"{label}.{key}"]
                state[key] = (
                    torch.from_numpy(raw.copy())
                    if torch.is_tensor(current)
                    else json.loads(str(raw))
                )
            net.load_state_dict(state, strict=True)
        (jitter,) = [
            m for m in model.prior.modules() if isinstance(m, NormalNoiseManipulator)
        ]
        jitter.sigma = spec["draw_jitter"]
        draws = np.stack(
            [model.sample(g, 4096, seed=8003 + seed)[:, 0] for g in range(N_GROUPS)]
        )
        np.testing.assert_array_equal(draws, w["draws"])
        np.testing.assert_array_equal(
            np.quantile(draws, [0.1, 0.25, 0.5, 0.75, 0.9], axis=1), w["quantiles_3000"]
        )


if __name__ == "__main__":
    torch.set_num_threads(1)
    specification = json.loads(SPEC_FILE.read_text())
    for fold in range(4):
        for variant in specification["variants"]:
            for seed in specification["seeds"]:
                verify(fold, variant, seed, specification)
    print("Reconstructed final draws from all 16 fitted states")

"""Replay the standalone diagnostic. Fixed interface, no dependence on the assay stack."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def fingerprint(v):
    return hashlib.sha256(np.asarray(v, dtype="<f8").tobytes()).hexdigest()


def independent(x, steps=1200):
    import torch
    from particlegan import GANTrainer, get_recipe, init
    from torch import nn

    torch.set_num_threads(1)
    torch.manual_seed(0)
    torch.use_deterministic_algorithms(True)
    if (
        np.asarray(x).shape != (20, 16)
        or not np.isfinite(x).all()
        or np.abs(x).max() > 1
    ):
        raise ValueError("20 bounded examples required")
    spec = get_recipe(
        "unified_v17", batch_size=128, z_dim=12, num_particles=256, total_steps=1200
    )

    def block(n, m):
        return [nn.Linear(n, 64), nn.LeakyReLU(negative_slope=0.2), nn.Linear(64, m)]

    generator = nn.Sequential(*block(12, 16), nn.Tanh())
    discriminator = nn.Sequential(*block(16, 1))
    for model in (generator, discriminator):
        init.deterministic_orthogonal_(model, seed=0)
    prior = init.deterministic_orthogonal_(spec.make_prior(), seed=0)
    optimizer = GANTrainer(spec, generator, discriminator, prior=prior, seed=0)
    examples = torch.tensor(x, dtype=torch.float32)
    rng = torch.Generator().manual_seed(1)
    for i in range(steps):
        sample = torch.randint(len(examples), (128,), generator=rng)
        optimizer.step(examples[sample])
        if (i + 1) % 200 == 0:
            print(i + 1, flush=True)
    if optimizer.completed_steps != steps:
        raise ValueError("Training interrupted")
    proposals = optimizer.sample(24, generator=torch.Generator().manual_seed(2))
    values = proposals.detach().cpu().numpy().astype(float)
    if (
        values.shape != (24, 16)
        or not np.isfinite(values).all()
        or abs(values).max() > 1
    ):
        raise ValueError("Invalid proposals")
    return values


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("--train", action="store_true")
    args = p.parse_args()
    d = json.loads(args.path.read_text())
    x = d["examples"]
    if (
        fingerprint(x) != d["examples_sha256"]
        or fingerprint(d["draws"]) != d["draws_sha256"]
    ):
        raise ValueError("Stored values changed")
    if args.train:
        from importlib.metadata import version

        if version("particlegan") != "0.18.0":
            raise ValueError("Use the archived release")
        v = independent(x)
        print(d["target"], d["population"], fingerprint(v))
        np.testing.assert_array_equal(v, np.asarray(d["draws"]))
    else:
        print(d["target"], d["population"], "archive verified")


if __name__ == "__main__":
    main()

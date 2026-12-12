"""Learn a distribution of successful decision weights, never an RNA outcome."""

import sys
from pathlib import Path

import numpy as np
import torch
from particlegan import GANTrainer, get_recipe, init
from torch import nn

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "current_v17"))
from v17 import SEEDS, configuration

DIM = 16
KEEP = (20, 24)
POPULATION = 64
DRAW = 24
CHECKPOINTS = (750, 1200, 3000)
SHORT = 4


def check(table, n):
    x = np.asarray(table)
    if x.shape != (n, DIM) or not np.isfinite(x).all() or np.max(abs(x)) > 1:
        raise ValueError("Expected bounded, finite preferences")
    return x


def build(seed):
    spec = configuration()
    options = spec["variants"]["primary"].copy()
    scale = options.pop("prior_sigma")
    recipe = get_recipe(spec["recipe"], **spec["settings"], **options)

    def net(n, m):
        return nn.Sequential(
            nn.Linear(n, 64), nn.LeakyReLU(negative_slope=0.2), nn.Linear(64, m)
        )

    policy = nn.Sequential(net(recipe.z_dim, DIM), nn.Tanh())
    critic = net(DIM, 1)
    init.deterministic_orthogonal_(policy, seed=seed)
    init.deterministic_orthogonal_(critic, seed=seed + 1)
    prior = recipe.make_prior(sigma=scale)
    return GANTrainer(
        recipe, policy, critic, prior=prior, seed=seed, serial_backward=True
    ), recipe.batch_size


def stream(seed):
    return torch.Generator(device="cpu").manual_seed(seed)


def propose(examples, seed, steps=CHECKPOINTS, builder=build):
    if (
        seed not in SEEDS
        or len(examples) not in KEEP
        or sorted(set(steps)) != list(steps)
        or not steps
        or steps[0] <= 0
    ):
        raise ValueError("Search settings")
    data = torch.tensor(
        check(examples, len(examples)), dtype=torch.float32, device="cpu"
    )
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    results = {}
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(seed)
        trainer, batch = builder(seed)
        rng = stream(seed + 11)
        for i in range(1, steps[-1] + 1):
            ix = torch.randint(len(data), (batch,), generator=rng)
            trainer.step(data.index_select(0, ix))
            if i in steps:
                if trainer.completed_steps != i:
                    raise ValueError("Optimizer did not complete")
                v = (
                    trainer.sample(DRAW, generator=stream(seed + 12))
                    .detach()
                    .cpu()
                    .numpy()
                    .astype(np.float64)
                )
                results[i] = check(v, DRAW).copy()
                print(
                    "ParticleGAN",
                    seed,
                    len(data),
                    i,
                    "distinct",
                    len(np.unique(v, axis=0)),
                    "mean SD",
                    v.std(0).mean(),
                    flush=True,
                )
    return results


def gaussian(elite, seed):
    a = check(elite, KEEP[0])
    z = np.random.default_rng(seed + 13).standard_normal((DRAW, len(a)))
    mean = a.mean(0)
    samples = mean + z @ (a - mean) / np.sqrt(len(a) - 1)
    return check(samples.clip(-1, 1), DRAW)


if __name__ == "__main__":
    # Smoke test with no chemical data. Check sampling leaves the training path intact.
    a = np.random.default_rng(41).uniform(-1, 1, size=(20, DIM))
    x = propose(a, 22, (1, 10))
    y = propose(a, 22, (10,))
    np.testing.assert_array_equal(x[10], y[10])
    print("Replay passed")

"""Separate release, formulation, output nonlinearity and step size on fixed examples."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import torch
from scipy.spatial.distance import cdist
from torch import nn

from common import HERE

sys.path.insert(0, str(HERE.parent / "repurpose"))
from release import RELEASE, WHEEL, get_recipe, network, spec

SEEDS = (22, 251)
STEPS = (0, 300, 750, 1200)
ARMS = {f"{k}-{h}": (k, h, 0.014) for k in ("v17", "v21") for h in ("tanh", "linear")}
SMALL = {
    f"v21-{i}": ("v21", "linear", v) for i, v in enumerate((0.003, 0.001, 0.0003), 1)
}
ROOT = HERE / "proposals"
TRUTH = np.tile([1.0, -1.0], 8) / 4
TRIAL = {**ARMS, **SMALL}


def examples(seed):
    a = np.random.default_rng(seed).uniform(-1, 1, (64, 16))
    return a[np.argsort(-(a @ TRUTH), kind="stable")[:24]]


def stream(seed):
    return torch.Generator(device="cpu").manual_seed(seed)


def trainer(seed, arm):
    name, head, lr = TRIAL[arm]
    cfg = spec()
    if (
        RELEASE != "0.19.0"
        or cfg["recipe"] != "unified_v17"
        or tuple(cfg["seeds"]) != SEEDS
    ):
        raise ValueError("Different study")
    settings = cfg["variants"]["primary"].copy()
    settings["lr"] = lr
    sigma = settings.pop("prior_sigma")
    rule = get_recipe("unified_" + name, **cfg["settings"], **settings)

    def net(n, m):
        return nn.Sequential(nn.Linear(n, 64), nn.LeakyReLU(0.2), nn.Linear(64, m))

    g = nn.Sequential(
        net(rule.z_dim, 16), nn.Tanh() if head == "tanh" else nn.Identity()
    )
    d = net(16, 1)
    return network(seed, g, d, (rule, sigma))


def energy(a, b):
    return 2 * cdist(a, b).mean() - cdist(a, a).mean() - cdist(b, b).mean()


def metrics(a, v):
    w = v.clip(-1, 1)
    return {
        "energy": float(energy(a, w)),
        "raw_spread": float(v.std(0).mean()),
        "outside": float((abs(v) > 1).mean()),
        "spread": float(w.std(0).mean()),
        "example_spread": float(a.std(0).mean()),
        "center_error": float(np.linalg.norm(w.mean(0) - a.mean(0))),
        "projection": float((w @ TRUTH).mean()),
        "example_projection": float((a @ TRUTH).mean()),
        "mean_energy": float(energy(a, a.mean(0, keepdims=True))),
    }


def train(a, seed, arm):
    """Keep raw samples and any completed checkpoints. Never retry an arm."""
    if a.shape != (24, 16) or not np.isfinite(a).all() or np.abs(a).max() > 1:
        raise ValueError("Invalid example set")
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    real = torch.tensor(a, dtype=torch.float32)
    audit = {
        "seed": seed,
        "arm": arm,
        "config": list(TRIAL[arm]),
        "release": RELEASE,
        "wheel": WHEEL,
        "status": "completed",
        "steps": [],
    }
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(seed)
        tr = trainer(seed, arm)
        rng = stream(seed + 11)
        for step in range(STEPS[-1] + 1):
            if step:
                ix = torch.randint(len(a), (tr.recipe.batch_size,), generator=rng)
                try:
                    tr.step(real.index_select(0, ix))
                except torch.linalg.LinAlgError:
                    audit.update(status="LinAlgError", failed_at=step)
                    break
            if step in STEPS:
                if tr.completed_steps != step:
                    raise ValueError("Missing update")
                with torch.no_grad():
                    v = (
                        tr.sample(len(a), generator=stream(seed + 12))
                        .numpy()
                        .astype(float)
                    )
                    latent = tr.prior.base.z.detach().numpy().astype(float)
                if v.shape != a.shape:
                    raise ValueError("Invalid draw")
                if not np.isfinite(v).all() or not np.isfinite(latent).all():
                    audit.update(status="nonfinite", failed_at=step)
                    break
                audit["steps"].append(
                    dict(
                        step=step,
                        latent_spread=float(latent.std(0).mean()),
                        **metrics(a, v),
                        raw=v.tolist(),
                    )
                )
    return audit


def summarize(positive):
    if {(r["arm"], r["seed"]) for r in positive} != {
        (a, s) for a in TRIAL for s in SEEDS
    } or len(positive) != len(TRIAL) * len(SEEDS):
        raise ValueError("Incomplete control")
    score = {}
    for arm in SMALL:
        ok = [
            r["steps"][-1]["energy"]
            for r in positive
            if r["arm"] == arm
            and r["status"] == "completed"
            and r["steps"][-1]["step"] == 1200
        ]
        if len(ok) == len(SEEDS):
            score[arm] = float(np.mean(ok))
    return min(score, key=lambda a: (score[a], -SMALL[a][2])) if score else None


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("directory", type=Path)
    ap.add_argument("i", type=int, nargs="+")
    opts = ap.parse_args()
    opts.directory.mkdir(parents=True, exist_ok=True)
    jobs = [(arm, seed) for arm in TRIAL for seed in SEEDS]
    for i in opts.i:
        arm, seed = jobs[i]
        r = train(examples(seed), seed, arm)
        (opts.directory / f"{arm}-{seed}.json").write_text(
            json.dumps(r, allow_nan=False) + "\n"
        )
        t = r["steps"][-1]
        print(
            arm,
            seed,
            r["status"],
            t["step"],
            *[
                round(t[k], 5)
                for k in (
                    "energy",
                    "spread",
                    "raw_spread",
                    "outside",
                    "projection",
                    "example_projection",
                )
            ],
            flush=True,
        )


if __name__ == "__main__":
    main()

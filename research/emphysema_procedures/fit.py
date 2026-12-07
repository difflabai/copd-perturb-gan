"""Fit the frozen ALZ recipe on earlier valve outcomes and archive draws and weights."""

import argparse
import csv
import hashlib
import json
import sys
from importlib.metadata import version

import numpy as np
import torch

from sources import ROOT, save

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

SCALE = np.array([100.0, 100.0, 500.0])


def paired(rows):
    return np.array(
        [
            [float(r[k]) for k in ("fev1_relative_percent", "sgrqc_points", "walk_m")]
            for r in rows
            if r["footnote"] != "c" and r["collateral_ventilation"] != "Yes"
        ]
    )


def training(endpoint):
    if endpoint == "paired":
        path = ROOT / "valve_patients.csv"
        with path.open() as f:
            x = paired(csv.DictReader(f)) / SCALE
        return x, np.zeros(len(x), dtype=int), path
    path = ROOT / "impact.json"
    d = json.loads(path.read_text())[endpoint]
    n, y = np.array(d["n"]), np.array(d["improved"])
    if not np.allclose(np.round(100 * y / n, 1), d["published_percent"]):
        raise ValueError("IMPACT rates differ")
    return (
        np.repeat([-1.0, 1.0, -1.0, 1.0], np.column_stack([n - y, y]).ravel())[:, None],
        np.repeat([0, 1], n),
        path,
    )


def run(endpoint, variant, seed, write):
    spec = json.loads(SPEC_FILE.read_bytes())
    if (
        hashlib.sha256(SPEC_FILE.read_bytes()).hexdigest() != ALZ_SPEC_SHA256
        or version("particlegan") != spec["release"]
    ):
        raise ValueError("Release or ALZ formulation differs")
    check_pypi(spec)
    x, labels, path = training(endpoint)
    args = spec["variants"][variant].copy()
    lr = args.pop("lr")
    k = int(labels.max()) + 1
    with seeded_cpu_rng(seed):
        model = ConditionalPGAN(
            x.shape[1],
            k,
            seed,
            recipe_name=spec["recipe"],
            learning_rate=lr,
            settings=TrainingSettings(**spec["settings"], **args),
        )
        model.fit(x, labels, spec["updates"], min_condition_rows=2)
        if model.trainer.completed_steps != spec["updates"]:
            raise ValueError("Training incomplete")
        (noise,) = [
            m for m in model.prior.modules() if isinstance(m, NormalNoiseManipulator)
        ]
        if noise.sigma != args["prior_sigma"]:
            raise ValueError("Unexpected training noise")
        noise.sigma = spec["draw_jitter"]
        try:
            draws = np.stack(
                [model.sample(i, 4096, seed=8003 + seed) for i in range(k)]
            )
        finally:
            noise.sigma = args["prior_sigma"]
        if draws.shape != (k, 4096, x.shape[1]) or not np.isfinite(draws).all():
            raise ValueError("Unexpected draws")
        state = {"draws": draws}
        for prefix, module in (
            ("generator", model.G),
            ("critic", model.D),
            ("prior", model.prior),
        ):
            for key, v in module.state_dict().items():
                state[f"{prefix}.{key}"] = (
                    v.detach().cpu().numpy()
                    if torch.is_tensor(v)
                    else np.asarray(json.dumps(v, sort_keys=True))
                )
    name = f"{endpoint}-{variant}-{seed}"
    file = ROOT / "weights" / (name + ".npz")
    if write:
        file.parent.mkdir(exist_ok=True)
        np.savez_compressed(file, **state)
    else:
        with np.load(file, allow_pickle=False) as old:
            if set(old.files) != set(state) or any(
                not np.array_equal(old[k], v) for k, v in state.items()
            ):
                raise ValueError(f"Network or draws differ at {name}")
    if endpoint == "paired":
        fev, sgrq, walk = (draws[0] * SCALE).T
        probs = {
            "fev15": np.mean(fev >= 15),
            "health4": np.mean(sgrq <= -4),
            "walk25": np.mean(walk >= 25),
            "walk26": np.mean(walk >= 26),
            "health4_walk25": np.mean((sgrq <= -4) & (walk >= 25)),
        }
    else:
        probs = dict(
            zip(["usual", "valves"], (draws > 0).mean(axis=(1, 2)), strict=True)
        )
    save(
        "fits/" + name + ".json",
        {
            "endpoint": endpoint,
            "variant": variant,
            "seed": seed,
            "release": spec["release"],
            "formulation_sha256": ALZ_SPEC_SHA256,
            "source_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "updates": spec["updates"],
            "training_n": len(x),
            "probabilities": probs,
        },
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("endpoint", choices=["cat", "dyspnoea", "paired"])
    p.add_argument("variant", choices=["primary", "challenger"])
    p.add_argument("seed", type=int, choices=[22, 251])
    p.add_argument("--write", action="store_true")
    torch.set_num_threads(1)
    run(**vars(p.parse_args()))

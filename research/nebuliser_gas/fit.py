"""Fit late carbon-dioxide rise by early status in the first nebulisation."""

import argparse
import hashlib
import json
import sys
from importlib.metadata import version
from pathlib import Path

import numpy as np
import torch
from joint import reconstruct

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "replication_priorities/risk_readout"))
from train import ALZ_SPEC_SHA256, SPEC_FILE, NormalNoiseManipulator, check_pypi, fit


def run(variant, seed, write):
    spec = json.loads(SPEC_FILE.read_text())
    if hashlib.sha256(SPEC_FILE.read_bytes()).hexdigest() != ALZ_SPEC_SHA256:
        raise ValueError("ALZ reference formulation mismatch")
    if version("particlegan") != spec["release"]:
        raise ValueError("Installed release differs from ALZ")
    check_pypi(spec)
    source = reconstruct(json.loads((ROOT / "first_period.json").read_text()))
    weights = {}

    def capture(step, model):
        if step != spec["updates"]:
            return
        for part, module in [
            ("generator", model.G),
            ("critic", model.D),
            ("prior", model.prior),
        ]:
            for key, value in module.state_dict().items():
                weights[f"{part}.{key}"] = (
                    value.detach().cpu().numpy().copy()
                    if torch.is_tensor(value)
                    else np.asarray(json.dumps(value, sort_keys=True))
                )
        (noise,) = [
            m for m in model.prior.modules() if isinstance(m, NormalNoiseManipulator)
        ]
        sigma = noise.sigma
        noise.sigma = spec["draw_jitter"]
        try:
            weights["draws"] = np.stack(
                [
                    model.sample(i, 4096, seed=8003 + seed)
                    for i in range(len(source["total_by_early"]))
                ]
            )
        finally:
            noise.sigma = sigma

    rates, _ = fit(
        spec,
        variant,
        seed,
        np.array(source["total_by_early"]),
        np.array(source["events_by_early"]),
        after_step=capture,
    )
    assert np.array_equal(rates, (weights["draws"] > 0).mean(axis=(1, 2)))
    archive = ROOT / "weights" / f"{variant}-{seed}.npz"
    if write:
        archive.parent.mkdir(exist_ok=True)
        np.savez_compressed(archive, **weights)
    else:
        with np.load(archive, allow_pickle=False) as saved:
            if set(weights) != set(saved.files) or any(
                not np.array_equal(v, saved[k]) for k, v in weights.items()
            ):
                raise ValueError(f"Refit differs at {archive.name}")
    print(variant, seed, rates.tolist(), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("variant", choices=["primary", "challenger"])
    p.add_argument("seed", type=int, choices=[22, 251])
    p.add_argument("--write", action="store_true")
    torch.set_num_threads(1)
    run(**vars(p.parse_args()))

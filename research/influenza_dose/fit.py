"""Train seasonal hospitalization forecasts on the Danish vaccine feasibility trial."""

import argparse
import csv
import hashlib
import json
import sys
from importlib.metadata import version
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "replication_priorities/risk_readout"))
from train import (
    ALZ_SPEC_SHA256,
    SPEC_FILE,
    NormalNoiseManipulator,
    check_pypi,
    fit,
    readouts,
)


def run(sampling, variant, seed, write):
    spec = json.loads(SPEC_FILE.read_text())
    if hashlib.sha256(SPEC_FILE.read_bytes()).hexdigest() != ALZ_SPEC_SHA256:
        raise ValueError("ALZ reference formulation mismatch")
    if version("particlegan") != spec["release"]:
        raise ValueError("Installed release differs from ALZ")
    check_pypi(spec)
    with (ROOT / "development.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    totals = np.array([int(r["total"]) for r in rows])
    events = np.array([int(r["admitted"]) for r in rows])
    assert [r["arm"] for r in rows] == ["high", "standard"]
    assert ((events > 0) & (events < totals)).all()
    factor = 128 if sampling == "enriched" else 1
    totals = totals + (factor - 1) * events
    events = factor * events
    weights = {
        "event_weight": np.array(factor),
        "source_sha256": np.array(
            hashlib.sha256((ROOT / "development.csv").read_bytes()).hexdigest()
        ),
    }

    def capture(step, model):
        if step not in (750, 1500, spec["updates"]):
            return
        if step != spec["updates"]:
            weights[f"risk_{step}"] = readouts(model, len(totals), seed, spec)[0]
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
                [model.sample(i, 4096, seed=8003 + seed) for i in range(len(totals))]
            )
        finally:
            noise.sigma = sigma

    rates, _ = fit(
        spec,
        variant,
        seed,
        totals,
        events,
        after_step=capture,
    )
    assert np.array_equal(rates, (weights["draws"] > 0).mean(axis=(1, 2)))
    archive = ROOT / "weights" / f"{sampling}-{variant}-{seed}.npz"
    if write:
        archive.parent.mkdir(exist_ok=True)
        np.savez_compressed(archive, **weights)
    else:
        with np.load(archive, allow_pickle=False) as saved:
            if set(weights) != set(saved.files) or any(
                not np.array_equal(v, saved[k]) for k, v in weights.items()
            ):
                raise ValueError(f"Refit differs at {archive.name}")
    print(sampling, variant, seed, rates.tolist(), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("sampling", choices=["original", "enriched"])
    p.add_argument("variant", choices=["primary", "challenger"])
    p.add_argument("seed", type=int, choices=[22, 251])
    p.add_argument("--write", action="store_true")
    torch.set_num_threads(1)
    run(**vars(p.parse_args()))

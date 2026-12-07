"""Fit only the opposite sequence's paired cycling differences at the two baseline strata."""

import argparse
import hashlib
import json
import sys
from importlib.metadata import version

import numpy as np
import torch
from source import ROOT, SEQUENCES, archive

sys.path.insert(0, str(ROOT.parent / "replication_priorities/risk_readout"))
from train import (
    ALZ_SPEC_SHA256,
    SPEC_FILE,
    ConditionalPGAN,
    TrainingSettings,
    check_pypi,
    readouts,
    seeded_cpu_rng,
)


def fit(held, variant, seed):
    spec = json.loads(SPEC_FILE.read_text())
    if (
        hashlib.sha256(SPEC_FILE.read_bytes()).hexdigest() != ALZ_SPEC_SHA256
        or version("particlegan") != spec["release"]
    ):
        raise ValueError("The ALZ formulation or installed ParticleGAN release changed")
    check_pypi(spec)
    src = (ROOT / "training" / f"{held}.json").read_bytes()
    data = json.loads(src)
    if data["held_sequence"] != held or data["training_sequence"] != next(
        s for s in SEQUENCES if s != held
    ):
        raise ValueError("Wrong training sequence")
    strata = [
        np.repeat([d for d, n in hist], [n for d, n in hist])
        for hist in data["gain_histograms"]
    ]
    sizes = [len(v) for v in strata]
    if len(sizes) != 2 or min(sizes) < 2:
        raise ValueError("Each stratum requires at least two training participants")
    x = np.tanh((np.concatenate(strata) / 100 - 1) / 2)
    config = spec["variants"][variant].copy()
    lr = config.pop("lr")
    with seeded_cpu_rng(seed):
        model = ConditionalPGAN(
            1,
            2,
            seed,
            recipe_name=spec["recipe"],
            learning_rate=lr,
            settings=TrainingSettings(**spec["settings"], **config),
        )
        model.fit(
            x[:, None],
            np.repeat(np.arange(2), sizes),
            spec["updates"],
            min_condition_rows=2,
        )
        if model.trainer.completed_steps != spec["updates"]:
            raise ValueError("Incomplete training")
        hard, _ = readouts(model, 2, seed, spec)
    return {
        "release": spec["release"],
        "formulation_sha256": ALZ_SPEC_SHA256,
        "training_sha256": hashlib.sha256(src).hexdigest(),
        "held_sequence": held,
        "variant": variant,
        "seed": seed,
        "training_people": sizes,
        "draws_per_stratum": 4096,
        "responder_draws": (hard * 4096).astype(int).tolist(),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("held", choices=SEQUENCES)
    parser.add_argument("variant", choices=["primary", "challenger"])
    parser.add_argument("seed", type=int, choices=[22, 251])
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(1)
    archive(
        ROOT / "fits" / f"{args.held}-{args.variant}-{args.seed}.json",
        fit(args.held, args.variant, args.seed),
        args.write,
    )

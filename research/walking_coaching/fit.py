"""Fit the unchanged ALZ model using only the opposite coaching arm."""

import argparse
import hashlib
import json
import sys
from importlib.metadata import version

import numpy as np
import torch

from source import ARMS, ROOT, archive

sys.path.insert(0, str(ROOT.parent / "replication_priorities/risk_readout"))
from train import ALZ_SPEC_SHA256, SPEC_FILE, check_pypi, fit


def run(held, variant, seed):
    spec = json.loads(SPEC_FILE.read_bytes())
    if (
        hashlib.sha256(SPEC_FILE.read_bytes()).hexdigest() != ALZ_SPEC_SHA256
        or version("particlegan") != spec["release"]
    ):
        raise ValueError("ParticleGAN or ALZ reference formulation changed")
    check_pypi(spec)
    raw = (ROOT / "training" / f"{held}.json").read_bytes()
    source = json.loads(raw)
    totals, events = np.array(source["total"]), np.array(source["declines"])
    if (
        source["held"] != held
        or source["training"] != next(a for a in ARMS if a != held)
        or len(totals) != 3
        or min(totals) < 2
        or any(events < 0)
        or any(events > totals)
    ):
        raise ValueError("Invalid opposite-arm training data")
    probs, _ = fit(spec, variant, seed, totals, events)
    return {
        "held": held,
        "release": spec["release"],
        "formulation_sha256": ALZ_SPEC_SHA256,
        "training_sha256": hashlib.sha256(raw).hexdigest(),
        "variant": variant,
        "seed": seed,
        "draws_per_state": 4096,
        "decline_draws": np.rint(probs * 4096).astype(int).tolist(),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("held", choices=ARMS)
    p.add_argument("variant", choices=["primary", "challenger"])
    p.add_argument("seed", type=int, choices=[22, 251])
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    torch.set_num_threads(1)
    archive(
        ROOT / "fits" / f"{args.held}-{args.variant}-{args.seed}.json",
        run(args.held, args.variant, args.seed),
        args.write,
    )

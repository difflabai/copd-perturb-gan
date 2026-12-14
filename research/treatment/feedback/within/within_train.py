"""Fit exactly one preference controller with original CPU import order."""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]


def fit(d, mode, seed, write, retry):
    sys.path.insert(0, str(BASE))
    # Import order deliberately matches the two archived library environments.
    # isort: off
    if mode == "game":
        import torch
        from controller import controller
    else:
        import numpy  # noqa: F401  # Load NumPy's MKL first, as in feedback_train.py
        import torch
        from feedback_train import draw
    from feedback_train import tensor_hash
    from v17 import VERSION, configuration

    from within_data import check, folder, save
    # isort: on

    if retry is None:
        if os.environ.get("MKL_CBWR") != "COMPATIBLE":
            raise ValueError("Default fit uses compatibility mode")
    elif mode != "game" or "MKL_CBWR" in os.environ or "cholesky" not in retry.lower():
        raise ValueError("Invalid retry")
    root = folder(d)
    e = check(json.loads((root / f"examples-{seed}.json").read_text()), 20)
    print(d, mode, seed, tensor_hash(e), flush=True)
    if mode == "primary":
        a, failures = draw(e, seed)
    else:
        failures = [] if retry is None else [retry]
        try:
            a = controller(e)
        except torch.linalg.LinAlgError as err:
            if "cholesky" not in str(err).lower():
                raise
            if retry is None:
                env = os.environ.copy()
                del env["MKL_CBWR"]
                subprocess.run(
                    [sys.executable, "-B", "-u", *sys.argv, "--retry", str(err)],
                    env=env,
                    check=True,
                )
                return
            failures.append(str(err))
            a = None
    if (a is None) != (len(failures) == 2):
        raise ValueError("Invalid fit status")
    doc = {
        "target": d,
        "mode": mode,
        "population": seed,
        "steps": 1200,
        "examples_sha256": tensor_hash(e),
        "version": VERSION,
        "recipe": configuration()["recipe"],
        "trainer": 0 if mode == "game" else seed,
        "minibatch": 1 if mode == "game" else seed + 11,
        "sampler": 2 if mode == "game" else seed + 12,
        "failures": failures,
        "draws": None if a is None else a.tolist(),
    }
    save(root / f"{mode}-{seed}.json", doc, write)
    print(
        d, mode, seed, len(failures), "failure" if a is None else "complete", flush=True
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("study", choices=["copd", "osteo", "alz"])
    p.add_argument("mode", choices=["primary", "game"])
    p.add_argument("seed", type=int, choices=[22, 251])
    p.add_argument("--write", action="store_true")
    p.add_argument("--retry")
    args = p.parse_args()
    fit(args.study, args.mode, args.seed, args.write, args.retry)

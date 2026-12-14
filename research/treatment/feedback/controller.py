"""Secondary controller configuration. Only the initial examples differ between cohorts."""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import torch

# isort: off
from fitness import initial, sources
from feedback_train import tensor_hash
from membership import TASKS, directory, save
from propose import DRAW, SEEDS, check, stream
from v17 import VERSION, configuration
from variation import alternate


def controller(examples):
    data = torch.tensor(check(examples, 20), dtype=torch.float32, device="cpu")
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(0)
        trainer, size = alternate(0)
        rng = stream(1)
        for i in range(1, 1201):
            ix = torch.randint(len(data), (size,), generator=rng)
            trainer.step(data[ix])
            if i % 200 == 0:
                print(i, flush=True)
        if trainer.completed_steps != 1200:
            raise ValueError("Incomplete search")
        return check(
            trainer.sample(DRAW, generator=stream(2))
            .detach()
            .cpu()
            .numpy()
            .astype(float),
            DRAW,
        )


def path(d, seed):
    return directory(d) / f"draws/controller-{seed}.json"


def identity(d, seed, elite):
    return {
        "target": d,
        "mode": "controller",
        "initial": seed,
        "trainer": 0,
        "minibatch": 1,
        "sampler": 2,
        "steps": 1200,
        "examples_sha256": tensor_hash(elite),
        "recipe": configuration()["recipe"],
        "version": VERSION,
    }


def retrieve(d, seed, elite):
    doc = json.loads(path(d, seed).read_text())
    if (
        any(doc[k] != v for k, v in identity(d, seed, elite).items())
        or len(doc["failures"]) > 2
        or (doc["draws"] is None) != (len(doc["failures"]) == 2)
    ):
        raise ValueError("Controller provenance")
    return None if doc["draws"] is None else check(doc["draws"], DRAW)


def fit(d, seed, write, retry=None):
    if (
        os.getenv("MKL_CBWR") != "COMPATIBLE"
        if retry is None
        else "MKL_CBWR" in os.environ
    ):
        raise ValueError("Numerical backend")
    a, ix, *_ = initial(sources(d, "full")["initial"], seed)
    e = a[ix]
    failures = [] if retry is None else [retry]
    print(d, seed, "controller", flush=True)
    try:
        draws = controller(e).tolist()
    except torch.linalg.LinAlgError as err:
        if "cholesky" not in str(err).lower():
            raise
        failures.append(str(err))
        print(d, seed, failures, flush=True)
        if retry is None:
            env = os.environ.copy()
            del env["MKL_CBWR"]
            cmd = [
                sys.executable,
                "-B",
                "-u",
                str(Path(__file__).resolve()),
                d,
                "--seed",
                str(seed),
                "--retry",
                str(err),
            ]
            subprocess.run(cmd + (["--write"] if write else []), check=True, env=env)
            return
        draws = None
    save(
        path(d, seed),
        dict(**identity(d, seed, e), failures=failures, draws=draws),
        write,
    )
    retrieve(d, seed, e)
    print(d, seed, "failed" if draws is None else "complete", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("target", choices=TASKS)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--seed", choices=SEEDS, type=int)
    parser.add_argument("--retry")
    args = parser.parse_args()
    if args.retry is not None and (
        args.seed is None or "cholesky" not in args.retry.lower()
    ):
        raise ValueError("Factorization failure required")
    for s in [args.seed] if args.seed else SEEDS:
        fit(args.target, s, args.write, args.retry)

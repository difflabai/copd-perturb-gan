"""Train proposal distributions. Later readouts from the target are never loaded here."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import torch

# isort: off
from fitness import MODES, initial, sources
from membership import TASKS, directory, save
from propose import DRAW, SEEDS, check, propose
from v17 import VERSION, configuration

RUN = """
import os, sys, numpy as np, torch
from membership import TASKS
from propose import propose
if 'MKL_CBWR' in os.environ: raise ValueError("Default required")
try:
    x=propose(np.load(sys.argv[1],allow_pickle=False), int(sys.argv[3]),(1200,))[1200]
except torch.linalg.LinAlgError as err:
    print(str(err),file=sys.stderr)
    sys.exit(73)
np.save(sys.argv[2],x,allow_pickle=False)
"""


def tensor_hash(x):
    return hashlib.sha256(np.asarray(x, dtype="<f8").tobytes()).hexdigest()


def draw(elites, seed):
    if os.environ.get("MKL_CBWR") != "COMPATIBLE":
        raise ValueError("Set MKL_CBWR=COMPATIBLE")
    try:
        return propose(elites, seed, (1200,))[1200], []
    except torch.linalg.LinAlgError as err:
        failures = [str(err)]
    if "cholesky" not in failures[0].lower():
        raise ValueError(failures)
    print("Factorization failure", failures)
    env = os.environ.copy()
    del env["MKL_CBWR"]
    with tempfile.TemporaryDirectory() as folder:
        a, b = Path(folder) / "input.npy", Path(folder) / "output.npy"
        np.save(a, elites, allow_pickle=False)
        proc = subprocess.run(
            [sys.executable, "-B", "-u", "-c", RUN, a, b, str(seed)],
            env=env,
            cwd=Path(__file__).resolve().parent,
            text=True,
            stderr=subprocess.PIPE,
            check=False,
        )
        if proc.returncode == 73:
            return None, failures + [proc.stderr.strip().splitlines()[-1]]
        if proc.returncode:
            raise ValueError(proc.stderr)
        return np.load(b, allow_pickle=False), failures


def archive(target, mode, seed, examples, train=False, write=False):
    path = directory(target) / f"draws/{mode}-{seed}.json"
    spec = configuration()
    args = {
        "target": target,
        "mode": mode,
        "seed": seed,
        "steps": 1200,
        "examples_sha256": tensor_hash(examples),
        "recipe": spec["recipe"],
        "version": VERSION,
    }
    if train:
        v, err = draw(examples, seed)
        save(
            path,
            dict(**args, failures=err, draws=None if v is None else v.tolist()),
            write,
        )
    data = json.loads(path.read_text())
    if (
        any(data[k] != v for k, v in args.items())
        or (data["draws"] is None) != (len(data["failures"]) == 2)
        or len(data["failures"]) > 2
    ):
        raise ValueError("Wrong draw archive")
    return None if data["draws"] is None else check(data["draws"], DRAW)


def run(target, mode, seed, train, write):
    pools = sources(target, mode)
    s, idx, _, _, _ = initial(pools["initial"], seed)
    print(target, mode, seed, "training" if train else "replaying", flush=True)
    x = archive(target, mode, seed, s[idx], train, write)
    print(target, mode, seed, "failed" if x is None else "complete", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("target", choices=TASKS)
    parser.add_argument("--mode", choices=MODES)
    parser.add_argument("--seed", choices=SEEDS, type=int)
    parser.add_argument("--train", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for mode in [args.mode] if args.mode else MODES:
        for seed in [args.seed] if args.seed else SEEDS:
            run(args.target, mode, seed, args.train, args.write)

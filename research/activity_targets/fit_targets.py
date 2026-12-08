"""Train the four held-participant folds with the common ParticleGAN formulation."""

import argparse
import hashlib
import itertools
import json
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor

import torch
from source import HERE, design

sys.path.insert(0, str(HERE.parent))
from valve_walking.fit import SPEC_FILE, check_pypi, fit_values


def data(fold):
    d = design()
    source = d[d.fold != fold]
    raw = source[["steps_pre", "gap", "gain"]].to_numpy(float)
    digest = hashlib.sha256(
        "\n".join(source.index).encode() + raw.astype("<f8").tobytes()
    ).hexdigest()
    return source, raw, digest


def fit(fold, variant, seed, write):
    torch.set_num_threads(1)
    _, raw, digest = data(fold)
    fit_values(
        f"fold{fold}",
        variant,
        seed,
        write,
        raw,
        digest,
        HERE / "weights",
        verify_wheel=False,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    p.add_argument("--jobs", type=int, default=1)
    a = p.parse_args()
    spec = json.loads(SPEC_FILE.read_bytes())
    check_pypi(spec)
    print("Verified", spec["release"], spec["recipe"], flush=True)
    with ProcessPoolExecutor(
        max_workers=a.jobs, mp_context=multiprocessing.get_context("spawn")
    ) as pool:
        jobs = [
            pool.submit(fit, *k, a.write)
            for k in itertools.product(range(4), spec["variants"], spec["seeds"])
        ]
        for job in jobs:
            job.result()

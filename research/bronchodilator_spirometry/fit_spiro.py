"""Fit or verify the four development models with the released ALZ formulation."""

import argparse
import itertools
import json
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import torch

from spirometry import HERE, training

sys.path.insert(0, str(HERE.parent))
from valve_walking.fit import SPEC_FILE, check_pypi, fit_values


def fit(data, variant, seed, write):
    torch.set_num_threads(1)
    raw, digest = data
    fit_values(
        "development",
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
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    p.add_argument("--jobs", type=int, default=1)
    a = p.parse_args()
    spec = json.loads(SPEC_FILE.read_bytes())
    check_pypi(spec)
    d, raw, digest = training(a.cache)
    print(
        "Verified", spec["release"], spec["recipe"], "development", len(d), flush=True
    )
    with ProcessPoolExecutor(
        max_workers=a.jobs, mp_context=multiprocessing.get_context("spawn")
    ) as pool:
        jobs = [
            pool.submit(fit, (raw, digest), v, s, a.write)
            for v, s in itertools.product(spec["variants"], spec["seeds"])
        ]
        for job in jobs:
            job.result()

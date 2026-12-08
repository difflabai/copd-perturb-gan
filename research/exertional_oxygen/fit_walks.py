"""Train the four whole-person folds with the reference ALZ ParticleGAN."""

import argparse
import itertools
import json
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import torch
from walk_data import HERE, people, training

sys.path.insert(0, str(HERE.parent))
from valve_walking.fit import SPEC_FILE, check_pypi, fit_values


def fit(data, fold, variant, seed, write):
    torch.set_num_threads(1)
    raw, digest = data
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
    p.add_argument("cache", type=Path)
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    spec = json.loads(SPEC_FILE.read_bytes())
    check_pypi(spec)
    d = people(a.cache)
    data = [training(d, fold) for fold in range(4)]
    print(
        "Verified",
        spec["release"],
        spec["recipe"],
        "room-air people",
        sum(d.oxygen == 0),
        flush=True,
    )
    with ProcessPoolExecutor(
        max_workers=a.jobs, mp_context=multiprocessing.get_context("spawn")
    ) as pool:
        jobs = [
            pool.submit(fit, data[fold], fold, v, s, a.write)
            for fold, v, s in itertools.product(
                range(4), spec["variants"], spec["seeds"]
            )
        ]
        for job in jobs:
            job.result()

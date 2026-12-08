"""Fit the ALZ model to four source dose profiles, or verify the archived weights."""

import argparse
import hashlib
import itertools
import json
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
import torch

from registry import ENDPOINTS, HERE

sys.path.insert(0, str(HERE.parent))
from valve_walking.fit import SPEC_FILE, check_pypi, fit_values


def profiles():
    frame = pd.read_csv(HERE / "source.csv").pivot(
        index="dose", columns="endpoint", values="effect"
    )
    assert (
        list(frame.index) == [25, 75, 150, 300] and frame[ENDPOINTS].notna().all().all()
    )
    return np.column_stack([np.log(frame.index.to_numpy()), frame[ENDPOINTS]])


def run(setting, seed, write):
    torch.set_num_threads(1)
    raw = profiles()
    digest = hashlib.sha256(raw.astype("<f8").tobytes()).hexdigest()
    fit_values(
        "dose", setting, seed, write, raw, digest, HERE / "weights", verify_wheel=False
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    spec = json.loads(SPEC_FILE.read_bytes())
    check_pypi(spec)
    print(f"Verified PyPI {spec['release']}, {spec['recipe']}", flush=True)
    with ProcessPoolExecutor(
        max_workers=a.jobs, mp_context=multiprocessing.get_context("spawn")
    ) as pool:
        jobs = [
            pool.submit(run, setting, seed, a.write)
            for setting, seed in itertools.product(spec["variants"], spec["seeds"])
        ]
        for job in jobs:
            job.result()

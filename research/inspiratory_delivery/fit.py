"""Train the common ALZ model separately on each drug's observed flow-bin summaries."""

import argparse
import hashlib
import itertools
import json
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor

import pandas as pd
import torch

from source import ARMS, HERE

sys.path.insert(0, str(HERE.parent))
from valve_walking.fit import SPEC_FILE, check_pypi, fit_values


def values(arm):
    d = pd.read_csv(HERE / "source_knots.csv")
    raw = d.loc[d.arm == arm, ["bin", "q", "change_ml"]].to_numpy(float)
    assert raw.shape == (24, 3)
    return raw, hashlib.sha256(raw.astype("<f8").tobytes()).hexdigest()


def fit(arm, setting, seed, write):
    torch.set_num_threads(1)
    raw, digest = values(arm)
    fit_values(
        arm, setting, seed, write, raw, digest, HERE / "weights", verify_wheel=False
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    spec = json.loads(SPEC_FILE.read_bytes())
    check_pypi(spec)
    print("Verified PyPI", spec["release"], spec["recipe"], flush=True)
    with ProcessPoolExecutor(
        max_workers=a.jobs, mp_context=multiprocessing.get_context("spawn")
    ) as pool:
        jobs = [
            pool.submit(fit, *job, a.write)
            for job in itertools.product(ARMS, spec["variants"], spec["seeds"])
        ]
        for f in jobs:
            f.result()

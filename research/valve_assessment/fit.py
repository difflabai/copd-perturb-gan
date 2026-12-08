"""Fit or replay every pretreatment walking forecast using the shared COPD/ALZ trainer."""

import argparse
import hashlib
import itertools
import json
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor
from importlib.metadata import version

import numpy as np
import torch

from source import HERE, SOURCES, values

sys.path.insert(0, str(HERE.parent))
from valve_walking.fit import ALZ_SPEC_SHA256, SPEC_FILE, check_pypi, fit_values


def run(source, setting, seed, write):
    torch.set_num_threads(1)
    raw = values(source)
    digest = hashlib.sha256(np.asarray(raw, dtype="<f8").tobytes()).hexdigest()
    fit_values(
        source, setting, seed, write, raw, digest, HERE / "weights", verify_wheel=False
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--source", choices=SOURCES)
    p.add_argument("--setting", choices=("primary", "challenger"))
    p.add_argument("--seed", type=int, choices=(22, 251))
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    spec = json.loads(SPEC_FILE.read_bytes())
    assert hashlib.sha256(SPEC_FILE.read_bytes()).hexdigest() == ALZ_SPEC_SHA256
    assert version("particlegan") == spec["release"]
    check_pypi(spec)
    print(f"Verified ParticleGAN {spec['release']} and {spec['recipe']}", flush=True)
    jobs = itertools.product(
        [a.source] if a.source else SOURCES,
        [a.setting] if a.setting else spec["variants"],
        [a.seed] if a.seed else spec["seeds"],
    )
    with ProcessPoolExecutor(
        max_workers=a.jobs, mp_context=multiprocessing.get_context("spawn")
    ) as pool:
        futures = [
            pool.submit(run, source, setting, seed, a.write)
            for source, setting, seed in jobs
        ]
        for future in futures:
            future.result()

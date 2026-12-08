"""Fit or replay the frozen ALZ reference on high-intensity crossover pairs."""

import argparse
import itertools
import json
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from source import HERE, table, train_values, training

sys.path.insert(0, str(HERE.parent))
from valve_walking.fit import SPEC_FILE, check_pypi, fit_values

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    spec = json.loads(SPEC_FILE.read_bytes())
    check_pypi(spec)
    frame = training(args.cache)
    table(frame, "training_pairs.csv", args.write)
    values, digest = train_values(frame)
    print(spec["release"], spec["recipe"], len(values), "training people", flush=True)
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=multiprocessing.get_context("spawn")
    ) as pool:
        jobs = [
            pool.submit(
                fit_values,
                "cycle",
                setting,
                seed,
                args.write,
                values,
                digest,
                HERE / "weights",
                verify_wheel=False,
            )
            for setting, seed in itertools.product(spec["variants"], spec["seeds"])
        ]
        for job in jobs:
            job.result()

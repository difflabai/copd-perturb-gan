"""Train the source-arm models on lung-healthy placebo and NR participants."""

import argparse
import itertools
import json
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from data import HERE, inputs

sys.path.insert(0, str(HERE.parent))
from valve_walking.fit import SPEC_FILE, check_pypi, fit_values

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    spec = json.loads(SPEC_FILE.read_bytes())
    check_pypi(spec)
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=multiprocessing.get_context("spawn")
    ) as pool:
        tasks = []
        for arm in ["NR", "Placebo"]:
            raw, digest = inputs(args.cache, arm)
            for setting, seed in itertools.product(spec["variants"], spec["seeds"]):
                tasks.append(
                    pool.submit(
                        fit_values,
                        arm,
                        setting,
                        seed,
                        args.write,
                        raw,
                        digest,
                        HERE / "weights",
                        verify_wheel=False,
                    )
                )
        for task in tasks:
            task.result()

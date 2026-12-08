"""Fit the randomized development arms with the ALZ reference settings."""

import argparse
import itertools
import json
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from source import ARMS, HERE, development, inputs, save, source, split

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
    path = source(args.cache)
    dev = development(path, split(path))
    save(dev, "development.csv", args.write)
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=multiprocessing.get_context("spawn")
    ) as pool:
        futures = []
        for arm, variant, seed in itertools.product(
            ARMS, spec["variants"], spec["seeds"]
        ):
            raw, digest = inputs(dev.loc[dev.arm.eq(arm)])
            futures.append(
                pool.submit(
                    fit_values,
                    arm,
                    variant,
                    seed,
                    args.write,
                    raw,
                    digest,
                    HERE / "weights",
                    verify_wheel=False,
                )
            )
        for future in futures:
            future.result()

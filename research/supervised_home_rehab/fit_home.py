"""Fit or reproduce separate distributions of baseline function and gain by arm."""

import argparse
import itertools
import json
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from trial import HERE, baseline, development

sys.path.insert(0, str(HERE.parent))
from valve_walking.fit import SPEC_FILE, check_pypi, fit_values


def fit(arm, setting, seed, data, write):
    raw, digest = data
    fit_values(
        f"arm{arm}",
        setting,
        seed,
        write,
        raw,
        digest,
        HERE / "weights",
        verify_wheel=False,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    spec = json.loads(SPEC_FILE.read_bytes())
    check_pypi(spec)
    d = baseline(args.cache)
    groups = {arm: development(args.cache, d, arm) for arm in [1, 2]}
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=multiprocessing.get_context("spawn")
    ) as pool:
        jobs = [
            pool.submit(fit, arm, setting, seed, groups[arm], args.write)
            for arm, setting, seed in itertools.product(
                groups, spec["variants"], spec["seeds"]
            )
        ]
        for job in jobs:
            job.result()

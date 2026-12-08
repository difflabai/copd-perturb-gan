"""Fit the original ALZ recipe to the separate dose–event frequency tables."""

import argparse
import itertools
import json
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from trial import DEV, ENDPOINTS, HERE, inputs, margins, record

sys.path.insert(0, str(HERE.parent))
from valve_walking.fit import SPEC_FILE, check_pypi, fit_values

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    spec = json.loads(SPEC_FILE.read_bytes())
    check_pypi(spec)
    dev = margins(record(a.cache, DEV))
    print(dev.to_string(index=False), flush=True)
    with ProcessPoolExecutor(
        max_workers=a.jobs, mp_context=multiprocessing.get_context("spawn")
    ) as pool:
        futures = []
        for endpoint, variant, seed in itertools.product(
            ENDPOINTS, spec["variants"], spec["seeds"]
        ):
            values, digest = inputs(dev, endpoint)
            futures.append(
                pool.submit(
                    fit_values,
                    endpoint,
                    variant,
                    seed,
                    a.write,
                    values,
                    digest,
                    HERE / "weights",
                    verify_wheel=False,
                )
            )
        for f in futures:
            f.result()

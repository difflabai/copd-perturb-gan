"""Train the two ALZ reference settings separately on open and cell-covered texture."""

import argparse
import itertools
import json
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from fields import HERE, digest, source, training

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
    data = training(source(a.cache, 2))
    print(
        "Verified",
        spec["release"],
        spec["recipe"],
        {k: len(v) for k, v in data.items()},
        flush=True,
    )
    with ProcessPoolExecutor(
        max_workers=a.jobs, mp_context=multiprocessing.get_context("spawn")
    ) as pool:
        jobs = [
            pool.submit(
                fit_values,
                k,
                v,
                s,
                a.write,
                data[k],
                digest(k, data[k]),
                HERE / "weights",
                verify_wheel=False,
            )
            for k, v, s in itertools.product(data, spec["variants"], spec["seeds"])
        ]
        for job in jobs:
            job.result()

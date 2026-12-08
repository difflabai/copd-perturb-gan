"""Train the ALZ joint generator on paired development-patient differences."""

import argparse
import itertools
import json
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from chairs import HERE, inputs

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
    raw, digest = inputs(args.cache)
    print("Complete development patients", len(raw), flush=True)
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=multiprocessing.get_context("spawn")
    ) as pool:
        tasks = [
            pool.submit(
                fit_values,
                "chair",
                setting,
                seed,
                args.write,
                raw,
                digest,
                HERE / "weights",
                verify_wheel=False,
            )
            for setting, seed in itertools.product(spec["variants"], spec["seeds"])
        ]
        for job in tasks:
            job.result()

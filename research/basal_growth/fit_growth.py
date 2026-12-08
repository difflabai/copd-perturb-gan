"""Fit or exactly reproduce growth models in whole-scaffold training folds."""

import argparse
import itertools
import json
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from chemistry import features, split
from library import HERE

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
    d, bits = features(a.cache)
    print(
        "Verified",
        spec["release"],
        spec["recipe"],
        len(d),
        "compounds",
        d.scaffold.nunique(),
        "scaffolds",
        flush=True,
    )
    data = [split(d, bits, i) for i in range(5)]
    with ProcessPoolExecutor(
        max_workers=a.jobs, mp_context=multiprocessing.get_context("spawn")
    ) as pool:
        jobs = [
            pool.submit(
                fit_values,
                f"fold{i}",
                v,
                s,
                a.write,
                *data[i][:2],
                HERE / "weights",
                verify_wheel=False,
            )
            for i, v, s in itertools.product(range(5), spec["variants"], spec["seeds"])
        ]
        for j in jobs:
            j.result()

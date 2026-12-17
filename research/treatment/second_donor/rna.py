"""Recompute the existing matched drug screen across all verified identities."""

import argparse
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np

from source import HERE, ROOT, emit, read

sys.path.insert(0, str(ROOT / "wider_tests"))
import inputs
import recover
from inputs import make_axes


def build(cache=None, extract=False, check=False):
    if cache:
        with patch.multiple(recover, HERE=HERE, emit=emit, projects=lambda: [HERE]):
            if recover.D != "copd" or recover.ANCHOR != 5:
                raise ValueError("Wrong panel")
            if extract:
                recover.create(cache)
            recover.assemble(cache, check)
    with patch.object(inputs, "HERE", HERE):
        t, n = make_axes()
    emit("signals.csv", t, check)
    z = read("../wider_tests/signals.csv").set_index(["key", "pool"])
    y = t.set_index(["key", "pool"])
    ix = z.index.intersection(y.index)
    np.testing.assert_allclose(z.loc[ix], y.loc[ix], atol=1e-10, rtol=0)
    print("Confirmed overlap", len(ix), n)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--cache", type=Path)
    p.add_argument("--extract", action="store_true")
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    if a.extract and not a.cache:
        p.error("Choose a separate cache")
    build(**vars(a))

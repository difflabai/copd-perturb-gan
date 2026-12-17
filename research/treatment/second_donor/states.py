"""Reuse only identical prompts across archived airway runs."""

import argparse
import json
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np

from source import HERE, ROOT, emit, read

sys.path.insert(0, str(ROOT / "wider_tests"))
import vectors as engine

NAME = "second_donor"
PREVIOUS = engine.prior


def saved():
    old = PREVIOUS()
    path = ROOT / "wider_tests"
    meta = json.loads((path / "inference.json").read_text())
    prompts = read(path / "prompts.csv.gz")
    if meta["revision"] != engine.REV or meta["inputs"] != engine.stamp(
        ROOT / "cell_state/profiles.csv.gz"
    ):
        raise ValueError("Changed weights or profile")
    with np.load(path / "embeddings.npz") as z:
        index = z["index"].astype(str)
        bits = z["states"]
    np.testing.assert_array_equal(index, prompts.prompt_hash.to_numpy())
    if not all(meta[k] == v for k, v in engine.validate(bits, index).items()):
        raise ValueError("Changed values")
    for h, b in zip(index, bits, strict=True):
        if h in old and not np.array_equal(b, old[h]):
            raise ValueError("Conflicting archive")
        old[h] = b
    return old


def features():
    with patch.multiple(engine, HERE=HERE, D=NAME, emit=emit, prior=saved):
        return engine.features()


def run(cache=None, device="cuda:0", check=False, count=False):
    if cache or count:
        sys.path[:0] = [str(engine.CODE / "cell_state"), str(engine.CODE)]
        with patch.multiple(engine, HERE=HERE, D=NAME, emit=emit, prior=saved):
            if count:
                old = saved()
                n = sum(
                    h not in old for _, _, h, _ in engine.prompts(read("compounds.csv"))
                )
                print("New prompts", n)
                return
            engine.acquire(cache / NAME, device, check)
    print(NAME, {k: a.shape for k, a in features().items()})


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--cache", type=Path)
    p.add_argument("--device", default="cuda:0")
    p.add_argument("--check", action="store_true")
    p.add_argument("--count", action="store_true")
    run(**vars(p.parse_args()))

"""Run the existing airway CellGemma engine on a new, outcome-free manifest."""

import argparse
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

import numpy as np

import library_base as base
import three_net as net
from library_base import HERE, P, stamp

G = P / "cell"
INDEX = G / "prompts.csv.gz"
ARCHIVE = net.G
ENV = net.env


def archive():
    t, bits = net.stored()
    old = net.archive()
    for h, v in zip(t.prompt_hash, bits, strict=True):
        if h in old:
            np.testing.assert_array_equal(v, old[h])
        old[h] = v
    return old


def env():
    a = ENV()
    a["files"].update(
        {
            k.name: stamp(k)
            for k in [
                HERE / "library_net.py",
                ARCHIVE / "receipt.json",
                ARCHIVE / "states.npz",
            ]
        }
    )
    return a


@contextmanager
def panel(old):
    with patch.multiple(
        net, base=base, P=P, G=G, INDEX=INDEX, archive=lambda: old, env=env
    ):
        yield


def stored():
    with panel({}):
        return net.stored()


def run(model, cache, device, check, fresh):
    if net.D != "copd" or net.AMOUNTS != (5.0,):
        raise ValueError("Require airway model")
    with panel(archive()):
        if cache is None:
            net.inputs(model, check)
        else:
            net.run(model, cache, device, check, fresh)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("model", type=Path)
    p.add_argument("--cache", type=Path)
    p.add_argument("--device", default="cuda:0")
    p.add_argument("--fresh", action="store_true")
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))

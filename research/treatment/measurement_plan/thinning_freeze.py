"""Freeze the matched-size controls for the randomized plate comparison."""

import argparse
import json
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

import pandas as pd

import batch_control as bc
import batch_freeze as bf
import batch_inputs as bi
import batch_learn as bl
import thinning as th
from common import HERE, PINS, fingerprint, load, publish, same


@contextmanager
def scope(draw):
    if draw not in th.DRAWS:
        raise ValueError("Unknown draw")
    with (
        patch.object(bc, "OUT", th.OUT / draw),
        patch.object(bf, "OUT", th.OUT / draw),
        patch.object(bl, "controls", return_value=False),
    ):
        yield


def run(d, draw, group, cache, check):
    with scope(draw):
        bl.job(d, group, cache / draw, check)


def lock(d, draw):
    root = th.OUT / draw / d
    files = [
        HERE / f
        for f in (
            "THINNING_PLAN.md",
            "thinning.py",
            "thinning_freeze.py",
            "batch_learn.py",
            "batch_inputs.py",
            "batch_freeze.py",
            "batch_control.py",
        )
    ]
    files.extend(
        [
            bf.OUT / d / "lock.json",
            *[
                root / f
                for f in (
                    "stages.csv",
                    "support.csv",
                    "masks.csv",
                    "inputs.json",
                    "completion.csv",
                    "forecast.csv.gz",
                )
            ],
        ]
    )
    with scope(draw):
        for k in th.PARTS:
            if bl.ordered(d, k):
                files.extend(
                    root / k / f
                    for f in ("weights.csv", "selection.csv", "loss.csv", bf.mf.RECORD)
                )
    return {
        "plan": th.PLAN,
        "disease": d,
        "draw": draw,
        "release": bl.pm.RELEASE,
        "wheel": bl.pm.WHEEL,
        "hashes": {str(f.relative_to(HERE)): fingerprint(f) for f in files},
    }


def verify(d, draw, old, z):
    root = th.OUT / draw / d
    cols = list(load(bf.hr.OUT / d / "design.csv")) + ["block", "position"]
    if (
        not z[cols].equals(old[cols])
        or not z.columns.is_unique
        or z[bi.BASE].isna().any().any()
    ):
        raise ValueError("Incomplete or mismatched predictions")
    same(z[bi.BASE[:2]], old[bi.BASE[:2]])
    kind, seed = draw.split("-")
    expected, log = th.masks(load(bf.OUT / d / "masks.csv"), kind, int(seed))
    if not (
        load(root / "masks.csv").equals(expected[list(th.PARTS)])
        and load(root / "support.csv", dtype={"group": str}).equals(log)
    ):
        raise ValueError("Wrong shuffle")
    actual = load(root / "stages.csv")
    p = load(bf.OUT / d / "stages.csv", dtype={"group": str})
    p = p[p.group.ne(bi.ALL)].reset_index(drop=True)
    if not (
        len(p) == len(actual)
        and actual[["stage", "rows", "test", "group"]]
        .astype(str)
        .equals(p[["stage", "rows", "test", "group"]].astype(str))
    ):
        raise ValueError("Wrong amount budget")
    with scope(draw):
        for k, part in z.groupby("block"):
            if not part.supported.eq(bl.ordered(d, str(k))).all():
                raise ValueError("Inconsistent training support")


def frozen(d, draw, old):
    root = th.OUT / draw / d
    if lock(d, draw) != json.loads((root / "lock.json").read_text()):
        raise ValueError("Changed forecasts")
    z = load(root / "forecast.csv.gz")
    verify(d, draw, old, z)
    return z


def freeze(d, draw, cache, check):
    root = th.OUT / draw / d
    old = bf.frozen(d)[1]
    blocks = []
    logs = []
    hashes = {}
    with scope(draw):
        for k in th.PARTS:
            z, log, meta = bf.predict(d, k, cache / draw)
            blocks.append(z)
            logs.extend(log)
            hashes[k] = meta
    pred = pd.concat(blocks, ignore_index=True).sort_values(
        "position", ignore_index=True
    )
    pred.block = pred.block.astype(int)
    verify(d, draw, old, pred)
    publish(
        root / "completion.csv",
        pd.DataFrame(
            logs,
            columns=[
                "group",
                "form",
                "seed",
                "status",
                "failed_at",
                "order",
                "origin",
                "choices",
                "examples",
            ],
        ),
        check,
    )
    publish(root / "inputs.json", hashes, check)
    bi.mi.compressed(root / "forecast.csv.gz", pred, check)
    publish(root / "lock.json", lock(d, draw), check)
    frozen(d, draw, old)
    print(
        d, draw, len(logs), "fits", pred.supported.sum(), "of", len(pred), "supported"
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("disease", choices=PINS)
    p.add_argument("draw", choices=th.DRAWS)
    p.add_argument("cache", type=Path)
    p.add_argument("--group", choices=th.PARTS)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    if a.group is not None:
        run(a.disease, a.draw, a.group, a.cache, a.check)
    else:
        freeze(a.disease, a.draw, a.cache, a.check)

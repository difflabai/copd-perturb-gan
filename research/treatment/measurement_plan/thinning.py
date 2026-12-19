"""Distinguish shared lab batches from training volume on the same questions."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

import batch_control as bc
import batch_inputs as bi
from common import HERE, PINS, publish

PLAN = "7908ec69c5830f8892e36993b5208c0a7d19d0db"
OUT = HERE / "thinning"
AMOUNT = "amount"
TOGETHER = "together"
SEEDS = [20261219, 20261220, 20261221]
KINDS = [AMOUNT, TOGETHER]
DRAWS = [f"{k}-{s}" for k in KINDS for s in SEEDS]
PARTS = bi.GROUPS[1:]


def blocks(mask, kind):
    if kind == AMOUNT:
        yield from mask.groupby(["fold", "pert_dose"], sort=True).indices.values()
    elif kind == TOGETHER:
        by_set = defaultdict(list)
        for (fold, _), part in mask.groupby(["fold", "key"], sort=True):
            t = part.sort_values("pert_dose")
            by_set[fold, tuple(t.pert_dose)].append(t.index.to_numpy())
        for k in sorted(by_set):
            yield np.stack(by_set[k])
    else:
        raise ValueError("Unknown control")


def counts(mask, keep, joined):
    selected = mask.loc[keep]
    if joined:
        return Counter(
            (f, tuple(sorted(t.pert_dose)))
            for (f, _), t in selected.groupby(["fold", "key"])
        )
    return Counter(zip(selected.fold, selected.pert_dose, strict=True))


def masks(mask, kind, seed):
    if (
        not mask.index.equals(pd.RangeIndex(len(mask)))
        or mask.duplicated(["key", "pert_dose"]).any()
        or mask.groupby("family").fold.nunique().max() != 1
        or mask.isna().any().any()
    ):
        raise ValueError("Invalid rows")
    rng = np.random.default_rng(seed)
    out = mask.copy()
    info = []
    groups = list(blocks(mask, kind))
    if not np.array_equal(
        np.sort(np.concatenate([g.ravel() for g in groups])), np.arange(len(mask))
    ):
        raise ValueError("Incomplete partition")
    for part in PARTS:
        before = mask[part].to_numpy()
        if before.dtype != bool:
            raise ValueError("Need boolean exclusions")
        after = before.copy()
        for positions in groups:
            after[positions] = rng.permutation(before[positions], axis=0)
        for joined in [False, True] if kind == TOGETHER else [False]:
            if counts(mask, before, joined) != counts(mask, after, joined):
                raise ValueError("Changed amounts")
        out[part] = after
        info.append(
            {
                "group": part,
                "kept": after.sum(),
                "flags_changed": (after != before).sum(),
                "overlap": (after & ~before).sum(),
                "drugs": mask.loc[after, "key"].nunique(),
                "families": mask.loc[after, "family"].nunique(),
            }
        )
    return out, pd.DataFrame(info)


def run(d, draw, folder, check):
    kind, s = draw.split("-")
    design, pairs, mask, *rest = bi.source(d)
    new, log = masks(mask, kind, int(s))
    dest = OUT / draw
    publish(dest / d / "support.csv", log, check)
    publish(dest / d / "masks.csv", new[list(PARTS)], check)
    with (
        patch.object(bi, "source", return_value=(design, pairs, new, *rest)),
        patch.object(bi, "GROUPS", PARTS),
        patch.object(bc, "OUT", dest),
    ):
        bi.run(d, folder / draw, check)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("disease", choices=PINS)
    p.add_argument("draw", choices=DRAWS)
    p.add_argument("cache", type=Path)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    run(a.disease, a.draw, a.cache, a.check)

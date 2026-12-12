"""Apply the fixed split to labelled technical probes in the deposited matrix."""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import functools
import operator

from cohort import BASAL, BASAL_HASH, matrix

from orientation import classify, controls, univariate
from read_cel import EXPOSURE, EXPOSURE_HASH, save


def holm(p):
    p = np.asarray(p)
    assert p.ndim == 1 and np.isfinite(p).all() and np.all((p >= 0) & (p <= 1))
    order = np.argsort(p)
    score = np.empty_like(p, dtype=float)
    score[order] = np.minimum(
        1, np.maximum.accumulate(p[order] * np.arange(len(p), 0, -1))
    )
    return score


def partition(folder, extra):
    classes = {
        "control->affx->ercc-spike": 92,
        "control->affx->polya_spike": 39,
        "control->bgp->antigenomic": 23,
        "control->affx": 18,
        "control->affx->bac_spike": 18,
    }
    ids = {k: [] for k in classes}
    with (folder / "GPL17692.txt").open() as f:
        for row in f:
            if row.startswith("!platform_table_begin"):
                break
        idx = next(f).strip().split("\t").index("category")
        for row in f:
            if row.startswith("!platform_table_end"):
                break
            t = row.rstrip("\n").split("\t")
            if t[idx] in ids:
                ids[t[idx]].append(t[0])
    assert {k: len(v) for k, v in ids.items()} == classes
    old = controls(folder)
    missing = set(extra) - {
        i for table in [old, ids] for v in table.values() for i in v
    }
    unused = {i for table in [old, ids] for v in table.values() for i in v} - set(extra)
    print(
        "Extra",
        len(extra),
        "uncovered",
        len(missing),
        "outside extra",
        len(unused),
        flush=True,
    )
    assert (
        sum(map(len, old.values())) + sum(classes.values()) == len(extra) == 5391
        and not missing
        and not unused
    )
    out = {k.split("->")[-1]: v for k, v in ids.items()}
    assert len(out) == len(classes)
    out["combined"] = functools.reduce(operator.iadd, out.values(), [])
    return out


def run(folder):
    _, _, pre = matrix(folder, BASAL, BASAL_HASH)
    _, _, now = matrix(folder, EXPOSURE, EXPOSURE_HASH)
    ids = partition(folder, now.index.difference(pre.index))
    labels = sorted(
        [x for x in now.columns if not x.endswith("-Q")], key=lambda x: int(x[1:])
    )
    assert len(labels) == 8
    result = []
    for key, rows in ids.items():
        a, b = [
            now.loc[rows, [x + suffix for x in labels]].values.T
            for suffix in ["", "-Q"]
        ]
        levels = univariate(key, a.mean(1), b.mean(1))
        for mode in ["all", "remove_median"]:
            z = b - a
            if mode == "remove_median":
                z -= (np.median(b, axis=1) - np.median(a, axis=1))[:, None]
            result.append({"mode": mode, **levels, **classify(z)})
    x = pd.DataFrame(result)
    x["holm"] = x.groupby("mode")["p"].transform(holm)
    return x


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    table = run(args.folder)
    save("exogenous.csv", table, args.write)
    print(
        table[
            ["mode", "feature", "features", "cosine", "tail", "p", "holm", "hits"]
        ].to_string(index=False)
    )

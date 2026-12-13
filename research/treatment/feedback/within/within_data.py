"""Build distinct within-screen stages from the same refitted RNA features."""

import argparse
import hashlib
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "extension")]

# isort: off
from refit import TASKS, directory, inventory, read, save
from select_extra import get_batch
from fitness import rewards
from propose import POPULATION, KEEP, DIM, SEEDS, check

ROUND = "2026-12-13-within"
K = 5
LEARN = "initial"
CHOOSE = "selection"
TEST = "test"
HALF = "half"


def folder(d):
    return directory(d) / "within"


def rounds(d):
    return directory(d).parents[1] / "rounds" / ROUND


def digest(key):
    return hashlib.sha256(("within13|" + key).encode()).hexdigest()


def metadata(d):
    t = inventory()
    q = t[t.study.eq(d)].copy()
    dev = q[~q.use]
    groups = sorted(dev.group.unique(), key=digest)
    chosen = set(groups[2::3])
    initial = [f for f in groups if f not in chosen]
    half = set(initial[: (len(initial) + 1) // 2])
    q["split"] = np.select([q.use, q.group.isin(chosen)], [TEST, CHOOSE], default=LEARN)
    q["half"] = q.group.isin(half)
    if (
        q.groupby("group").split.nunique().max() != 1
        or set(q.split) != {TEST, LEARN, CHOOSE}
        or q.loc[q.use, ["tau", "any_rna"]].any().any()
        or not q.loc[q.half, "split"].eq(LEARN).all()
    ):
        raise ValueError("Unexpected family split")
    return q.sort_values("inchi")


def prepare(d, write):
    # Only rows in the previously published added cohort can supply training or selection labels.
    q = metadata(d)
    cols = ["id", "inchi", "group", "tau", "split", "half"]
    save(folder(d) / "membership.csv", q[cols], write)
    extra = read(directory(d) / "extension/selections.csv.gz")
    dev = q[q.split.ne(TEST)]
    obs = extra[extra.cohort.eq("added") & extra.method.eq("Gaussian")]
    if set(dev.inchi) != set(obs.inchi):
        raise ValueError("Development panel changed")
    r = dev[cols].merge(
        obs[["id", "inchi", "group", "outcome", "warning"]],
        on=["id", "inchi", "group"],
        how="inner",
        validate="1:1",
    )
    if len(r) != len(dev) or set(q.loc[q.use, "group"]) & set(r.group):
        raise ValueError("Not a development family")
    save(folder(d) / "development.csv", r, write)
    check_stages(d)
    print(
        d,
        r.groupby("split")
        .agg(
            total=("id", "size"),
            families=("group", "nunique"),
            hits=("outcome", lambda s: s.eq("pass").sum()),
            warnings=("warning", "sum"),
            prior=("tau", "sum"),
        )
        .to_string(),
        flush=True,
    )


def check_stages(d):
    q = metadata(d)
    mem = read(folder(d) / "membership.csv")
    pd.testing.assert_frame_equal(q[mem.columns].reset_index(drop=True), mem)
    dev = read(folder(d) / "development.csv")
    left = mem[mem.split.ne(TEST)]
    pd.testing.assert_frame_equal(left.reset_index(drop=True), dev[left.columns])
    if not dev.id.is_unique or set(dev.split) != {LEARN, CHOOSE}:
        raise ValueError("Test labels or missing data")
    return q, dev.set_index("id", verify_integrity=True)


def batch(d, stage):
    if stage not in (LEARN, CHOOSE, HALF, TEST):
        raise ValueError("Unknown stage")
    q, dev = check_stages(d)
    rows = q[q.half] if stage == HALF else q[q.split.eq(stage)]
    group = get_batch(rows, d)
    if group.y is not None:
        raise ValueError("Labels attached prematurely")
    if stage == TEST:
        return group
    return replace(group, y=rewards(dev.loc[group.ids]))


def payoff(y):
    x = np.asarray(y)
    if x.shape != (K,) or not set(x) <= {-1, 0, 1}:
        raise ValueError("Five signed outcomes required")
    return tuple(map(int, (x.sum(), (x > 0).sum(), x.cumsum().sum())))


def score(p, weights):
    if p.y is None:
        raise ValueError("No label in reserved assay")
    ids = np.stack([p.order(w) for w in weights])
    scores = [payoff(p.y[order]) for order in ids]
    order = sorted(
        range(len(scores)), key=lambda i: tuple(-v for v in scores[i]) + (i,)
    )
    return scores, order, ids


def examples(initial, seed):
    rng = np.random.default_rng(seed)
    start = rng.uniform(-1, 1, (POPULATION, DIM))
    pay, order, picks = score(initial, start)
    top = order[: KEEP[0]]
    return check(start[top], KEEP[0]), rng, start, top, pay, picks


def make_inputs(d, write):
    prepare(d, write)
    p = batch(d, LEARN)
    for seed in SEEDS:
        out = examples(p, seed)
        save(folder(d) / f"examples-{seed}.json", out[0].tolist(), write)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for d in TASKS:
        make_inputs(d, args.write)

"""Vary the training labels and splits without access to breathing or trial outcomes."""

import argparse
import json
import os
from dataclasses import replace
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path

import numpy as np
from sklearn.model_selection import StratifiedKFold

import airway_data as a
import airway_fit as af
import lung_fit as fit
from former_data import OUT, SEED
from v17 import SEEDS, STEPS

GROUP = 5
K = 3
N = 41160
REPEATS = 12
DRAWS = 199
FOLDS = tuple(range(K))
SEEDS_SPLIT = tuple(range(SEED, SEED + REPEATS + 1))
LOCK = OUT / "label_fits.npz"
PLAN = "2072f0bbeac896b23c34fb0afa5197938f88ab80"


def splits(y, draw):
    if (
        draw not in range(REPEATS + 1)
        or y.shape != (22,)
        or not np.array_equal(np.bincount(y), [14, 8])
    ):
        raise ValueError("Incorrect sample")
    cv = StratifiedKFold(K, shuffle=True, random_state=SEEDS_SPLIT[draw])
    return list(cv.split(np.arange(len(y)), y))


def assignments(t):
    y = t["labels"]
    masks = splits(y, 0)
    choices = []
    for f, (train, test) in enumerate(masks):
        np.testing.assert_array_equal(t[f"all_{f}"], train)
        np.testing.assert_array_equal(t[f"test_{f}"], test)
        choices.append(list(combinations(test, int(y[test].sum()))))
    if list(map(len, choices)) != [56, 35, 21]:
        raise ValueError("Study order changed")
    ids = np.asarray([sum(z, ()) for z in product(*choices)])
    labels = np.zeros((N, len(y)), dtype=y.dtype)
    labels[np.arange(N)[:, None], ids] = 1
    actual = np.flatnonzero((labels == y).all(axis=1)).item()
    others = np.delete(np.arange(N), actual)
    selected = np.r_[
        actual, np.random.default_rng(SEED).choice(others, size=DRAWS, replace=False)
    ]
    return labels, selected


def scopes(t):
    """Return one PCA and decoder per split and an index into unique training fits."""
    if (
        a.GROUPS[GROUP] != "small_former_former"
        or a.ARM != "v21-mixed"
        or SEED != a.SEED
    ):
        raise ValueError("Unexpected training group")
    labels, sel = assignments(t)
    for draw in range(REPEATS + 1):
        for f, (train, test) in enumerate(splits(t["labels"], draw)):
            local = dict(t)
            local[f"all_{f}"] = train
            local[f"test_{f}"] = test
            sp, x, *_ = a.build(local, GROUP, f, "all")
            sp = replace(
                sp,
                name=f"air{GROUP}-{f}-all" if draw == 0 else f"repartition{draw}-{f}",
            )
            order = np.r_[train, test]
            np.testing.assert_array_equal(sp.labels, t["labels"][order])
            np.testing.assert_array_equal(sp.train, np.arange(len(train)))
            if draw == 0 and sp.signature() != a.manifest()["training"][sp.name]:
                raise ValueError("Wrong projection")
            use = sel if draw == 0 else sel[:1]
            lookup = {}
            unique = []
            indices = []
            for i in use:
                y = labels[i, order]
                k = y[sp.train].tobytes()
                if k not in lookup:
                    lookup[k] = len(unique)
                    unique.append(replace(sp, labels=y))
                indices.append(lookup[k])
            yield draw, f, train, x, unique, np.asarray(indices, int)


def delta(state):
    z = state["support_" + str(STEPS[-1])].astype(float)
    if z.shape != (2, 64, 8) or not np.isfinite(z).all():
        raise ValueError("Broken model")
    return z[1].mean(0) - z[0].mean(0)


def jobs(t):
    for draw, f, _, _, unique, _ in scopes(t):
        for ix, sp in enumerate(unique):
            for seed in SEEDS:
                yield draw, f, ix, seed, sp


def key(draw, f, ix, seed):
    return f"d{draw}-f{f}-u{ix}-s{seed}"


def execute(j):
    draw, f, ix, seed, sp = j
    state = fit.fit(sp, a.ARM, seed)
    status = fit.verify(state, a.ARM, sp.name, seed, sp.signature())
    if status == "completed":
        direction = delta(state)
        if ix == draw == 0:
            _, previous = af.model(GROUP, f, "all", seed)
            if set(state) != set(previous):
                raise ValueError("Changed state fields")
            for k, v in state.items():
                np.testing.assert_array_equal(v, previous[k])
    else:
        direction = np.full(8, np.nan)
    return {
        "delta": direction,
        "signature": np.array(sp.signature()),
        "seed": np.array(seed),
        "status": np.array(status),
    }


def validate(path, j):
    *_, seed, sp = j
    with np.load(path, allow_pickle=False) as h:
        row = {k: h[k] for k in h.files}
    if (
        set(row) != {"delta", "signature", "seed", "status"}
        or row["signature"].item() != sp.signature()
        or row["seed"].item() != seed
        or row["delta"].shape != (8,)
    ):
        raise ValueError("Incorrect training record")
    if row["status"].item() == "completed":
        if not np.isfinite(row["delta"]).all():
            raise ValueError("Invalid model")
    elif not np.isnan(row["delta"]).all():
        raise ValueError("Failure recorded a direction")
    return row


def worker(t, path, part, parts, check=False):
    if not 0 <= part < parts:
        raise ValueError("Invalid job partition")
    if path.resolve().is_relative_to(OUT.parents[3]):
        raise ValueError("Use a private external directory")
    path.mkdir(parents=True, exist_ok=True)
    if not path.is_dir():
        raise ValueError("Not a directory")
    started = 0
    for i, j in enumerate(jobs(t)):
        if i % parts != part:
            continue
        k = key(*j[:-1])
        p = path / (k + ".npz")
        if p.exists():
            row = validate(p, j)
            if check:
                for name, v in execute(j).items():
                    np.testing.assert_array_equal(row[name], v)
        else:
            row = execute(j)
            temp = p.with_suffix(f".{os.getpid()}.tmp")
            with temp.open("xb") as h:
                np.savez_compressed(h, **row)
            os.link(temp, p)
            temp.unlink()
            validate(p, j)
        started += 1
        print(part, k, row["status"].item(), flush=True)
    print("complete", part, started, flush=True)


def load(folder):
    fit.eligible()
    af.lock()
    return a.cache(folder, GROUP)


def by_scope(t):
    names = []
    positions = []
    count = 0
    for draw, f, _, _, unique, ids in scopes(t):
        positions.append(
            np.arange(count, count + len(unique) * len(SEEDS)).reshape(
                len(unique), len(SEEDS)
            )[ids]
        )
        names.extend(
            [key(draw, f, i, seed) for i in range(len(unique)) for seed in SEEDS]
        )
        count += len(unique) * len(SEEDS)
    if len(names) != len(set(names)) or sum(map(len, positions)) != K * (
        DRAWS + 1 + REPEATS
    ):
        raise ValueError("Duplicate or missing run")
    return np.asarray(names), np.concatenate(positions)


def collect(t, path, check):
    _labels, _sel = assignments(t)
    keys, ix = by_scope(t)
    rows = []
    for i, j in enumerate(jobs(t)):
        if keys[i] != key(*j[:-1]):
            raise ValueError("Wrong assignment")
        rows.append(validate(path / (keys[i] + ".npz"), j))
    table = {
        "key": keys,
        "lookup": ix,
        "status": np.array([r["status"].item() for r in rows]),
        "delta": np.stack([r["delta"] for r in rows]),
    }
    if check:
        with np.load(LOCK, allow_pickle=False) as previous:
            if set(table) != set(previous.files):
                raise ValueError("Changed fields")
            for k, v in table.items():
                np.testing.assert_array_equal(previous[k], v)
    else:
        with LOCK.open("xb") as fd:
            np.savez_compressed(fd, **table)
    _, result = verify(t, check)
    print(result, flush=True)


def verify(t, check=True):
    with np.load(LOCK, allow_pickle=False) as f:
        keys, ix = by_scope(t)
        np.testing.assert_array_equal(f["key"], keys)
        np.testing.assert_array_equal(f["lookup"], ix)
        status = f["status"]
        z = f["delta"]
    if (
        z.shape != (len(keys), 8)
        or len(status) != len(keys)
        or not np.array_equal((status == "completed"), np.isfinite(z).all(1))
        or set(ix.ravel()) != set(range(len(keys)))
    ):
        raise ValueError("Invalid result table")
    labels, sel = assignments(t)
    info = {
        "particle_release": fit.VERSION,
        "wheel": fit.WHEEL_SHA256,
        "plan": PLAN,
        "models": len(keys),
        "completed": int(sum(status == "completed")),
        "before_caching": ix.size,
        "unique_assignments": N,
        "sampled_including_true": len(sel),
        "extra_splits": REPEATS,
        "label_digest": sha256(labels[sel].astype("u1").tobytes()).hexdigest(),
        "sha256": sha256(LOCK.read_bytes()).hexdigest(),
    }
    p = LOCK.with_suffix(".json")
    if check:
        if json.loads(p.read_text()) != info:
            raise ValueError("Changed fit or assignment digest")
    else:
        with p.open("x") as h:
            json.dump(info, h, sort_keys=True, indent=2)
            h.write("\n")
    data = z[ix]
    arrangements = (
        data[: K * (DRAWS + 1)]
        .reshape(K, DRAWS + 1, len(SEEDS), 8)
        .transpose(1, 0, 2, 3)
    )
    for fold in FOLDS:
        for col, seed in enumerate(SEEDS):
            np.testing.assert_array_equal(
                arrangements[0, fold, col], delta(af.model(GROUP, fold, "all", seed)[1])
            )
    real = data[K * (DRAWS + 1) :].reshape(REPEATS, K, len(SEEDS), 8)
    return (arrangements, real), info


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("cache", type=Path)
    cli.add_argument("scratch", type=Path)
    cli.add_argument("--worker", nargs=2, type=int)
    cli.add_argument("--check", action="store_true")
    a0 = cli.parse_args()
    payload = load(a0.cache)
    if a0.worker:
        worker(payload, a0.scratch, *a0.worker, check=a0.check)
    else:
        collect(payload, a0.scratch, a0.check)

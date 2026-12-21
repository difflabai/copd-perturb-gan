"""Generate first treated attack forecasts. No scoring or participant export."""

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
import torch
from particlegan.priors import NormalNoiseManipulator
from survival import (
    ARMS,
    COUNTS,
    HERE,
    SHA,
    km,
    metrics,
    read_time,
    save,
    split,
    training,
)

CURRENT = HERE.parent / "current_v17"
sys.path.insert(0, str(CURRENT))
import active_release as active
import label_fit as engine

if active.HERE != CURRENT or engine.HERE != CURRENT:
    raise ValueError("Use local model")
N = 4096
PRIMARY = "unified_v21"
SIZES = ("half", "full")
SEEDS = (22, 251)
STEPS = (300, 1000, 3000)
KNOWN = "known"
JOINT = "joint"
SHUFFLE = "shuffled"
BASE = "resample"
TASKS = [(r, k) for r in (PRIMARY, "unified_v17") for k in (KNOWN, JOINT)] + [
    (PRIMARY, SHUFFLE)
]
RECORDS = HERE / "conditional"
FILES = ["predictions.csv", "by_seed.csv", "diagnostics.csv"]
TARGET = f"{PRIMARY} {KNOWN} 3000"
NEGATIVE = f"{PRIMARY} {SHUFFLE} 3000"
KEYS = ["fold", "size", "arm", "model"]
METRICS = ["days365", "risk365", "days700", "risk700"]


def stamp(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def manifest():
    files = [CURRENT / p for p in ("label_fit.py", "v17.py", "active_release.py")] + [
        CURRENT.parent / "formulation.active.json"
    ]
    files += [
        HERE / p
        for p in (
            "CONDITIONAL_PLAN.md",
            "conditional_fit.py",
            "survival.py",
            "forecasts.csv",
            "alternative.csv",
            "accuracy.py",
        )
    ]
    return {
        "wheel": active.WHEEL_SHA256,
        "release": active.RELEASE,
        "source": SHA,
        "inputs": {str(p.relative_to(HERE.parent)): stamp(p) for p in files},
    }


def check_source(d):
    if (
        len(d) != 924
        or tuple(np.bincount(d.arm)) != COUNTS["episodes"]
        or not d.event.isin([0, 1]).all()
        or not d.row.is_unique
        or not d.day.ge(0).all()
    ):
        raise ValueError("Check the first treated event block")
    if not set(split(d)) == {0, 1, 2}:
        raise ValueError("Wrong split")


def groups(data, fold, size, mode):
    train = training(data, fold, size)
    if set(train.row) & set(data.row[split(data) == fold]):
        raise ValueError("Held row in training")
    if mode == SHUFFLE:
        rng = np.random.default_rng(9701 + fold)
        train = train.assign(arm=rng.permutation(train.arm.to_numpy()))
    result = []
    for k in range(2):
        a = train[train.arm == k]
        matrix = a[["day", "event"]].to_numpy(dtype=float)
        result.append(matrix)
        if not 0 < matrix[:, 1].mean() < 1:
            raise ValueError("Both event types are needed")
    return result


def times(m):
    return m[m[:, 1] == 1, 0], m[m[:, 1] == 0, 0]


def moments(arms, mode):
    if mode == JOINT:
        raw = np.vstack(arms)
        mu, sd = raw.mean(0), raw.std(0)
    else:
        pooled = [
            np.concatenate(x) for x in zip(*(times(v) for v in arms), strict=True)
        ]
        mu, sd = map(np.array, zip(*[(v.mean(), v.std()) for v in pooled], strict=True))
    if min(sd) <= 0 or not np.isfinite(mu + sd).all():
        raise ValueError("Invalid training scales")
    return mu, sd


def batches(arms, mode, seed, mu, sd):
    rng = np.random.default_rng(seed + 51)
    a = [times(m) for m in arms]
    while True:
        if mode == JOINT:
            batch = [v[rng.integers(len(v), size=32)] for v in arms]
        else:
            batch = [np.column_stack([rng.choice(t, 32) for t in pair]) for pair in a]
        order = rng.permutation(64)
        real = torch.from_numpy(
            ((np.vstack(batch)[order] - mu) / sd).astype(np.float32)
        )
        labels = torch.tensor(order // 32, dtype=torch.long)
        engine.check(labels, engine.MIXED)
        yield real, labels


def separate(event, censored, prob):
    if not 0 < prob < 1 or not len(event) or not len(censored):
        raise ValueError("Invalid known fraction")
    return km(
        np.r_[event, censored],
        np.repeat([1, 0], [len(event), len(censored)]),
        np.repeat(
            [prob / len(event), (1 - prob) / len(censored)], [len(event), len(censored)]
        ),
    )


def enumerated(m):
    a = separate(*times(m), m[:, 1].mean())
    b = km(*m.T)
    for x, y in zip(a, b, strict=True):
        np.testing.assert_allclose(x, y, rtol=0, atol=1e-12)
    return metrics(a)


@torch.no_grad()
def draw(loop, arm, seed):
    (noise,) = [
        m for m in loop.prior.modules() if isinstance(m, NormalNoiseManipulator)
    ]
    old = noise.sigma
    if old != 0.15:
        raise ValueError("Wrong training jitter")
    try:
        noise.sigma = 0.25
        stream = engine.stream(8003 + seed)
        z, _ = loop.prior.sample(
            N, generator=stream, noise_generator=engine.stream(18003 + seed)
        )
        labels = torch.full((N,), arm, dtype=torch.long)
        x = loop.g(z, labels).numpy().astype(float)
        if x.shape != (N, 2) or not np.isfinite(x).all():
            raise FloatingPointError("Invalid draws")
        return x
    finally:
        noise.sigma = old


def forecast(raw, arm, mode):
    if raw.shape != (N, 2) or not np.isfinite(raw).all():
        raise ValueError("Invalid simulation")
    p = arm[:, 1].mean()
    raw_days = raw[:, : 1 if mode == JOINT else 2]
    days = np.maximum(0, np.rint(raw_days))
    count = {
        "people": len(arm),
        "event_fraction": p,
        "negative": float((raw_days < 0).mean()),
        "beyond": float((raw_days > arm[:, 0].max()).mean()),
        "last_day": int(days.max()),
    }
    if mode != JOINT:
        curve = separate(*days.T, p)
        return {mode: metrics(curve)}, dict(**count, hard=p, fractional=p)
    day = days[:, 0]
    flag = (raw[:, 1] >= 0.5).astype(int)
    u = np.clip(raw[:, 1], 0, 1)
    soft = km(np.tile(day, 2), np.repeat([1, 0], N), np.r_[u, 1 - u])
    return {"hard": metrics(km(day, flag)), "fractional": metrics(soft)}, dict(
        **count, hard=flag.mean(), fractional=u.mean()
    )


def train(arms, recipe, mode, seed):
    mu, sd = moments(arms, mode)
    inputs = batches(arms, mode, seed, mu, sd)
    records = []
    diagnostics = []
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(seed)
        # The original cell model has 8 output coordinates. Only resize
        # generator output and critic input, retaining the release controls.
        with (
            patch.object(engine, "configuration", active.configuration),
            patch.object(engine, "DIM", 2),
        ):
            loop = engine.Loop(recipe, seed)
        for i in range(1, STEPS[-1] + 1):
            real, labels = next(inputs)
            loop.step(i, real, labels)
            if i not in STEPS:
                continue
            for k, arm in enumerate(arms):
                x = draw(loop, k, seed)
                pred, info = forecast(x * sd + mu, arm, mode)
                diagnostics.append(
                    dict(
                        arm=ARMS[k],
                        seed=seed,
                        recipe=recipe,
                        mode=mode,
                        step=i,
                        draw_sha256=hashlib.sha256(x.tobytes()).hexdigest(),
                        **info,
                    )
                )
                for name, row in pred.items():
                    records.append(
                        dict(
                            arm=ARMS[k], seed=seed, model=f"{recipe} {name} {i}", **row
                        )
                    )
    return records, diagnostics


def resample(arms, seed):
    rng = np.random.default_rng(8400 + seed)
    rows = []
    for k, m in enumerate(arms):
        enumerated(m)
        a, b = times(m)
        curve = separate(rng.choice(a, N), rng.choice(b, N), m[:, 1].mean())
        rows.append(dict(arm=ARMS[k], seed=seed, model=BASE, **metrics(curve)))
    return rows


def train_fold(data, fold):
    records = []
    diagnostics = []
    for size in SIZES:
        for seed in SEEDS:
            sampled = resample(groups(data, fold, size, KNOWN), seed)
            records.extend(dict(fold=fold, size=size, **r) for r in sampled)
            for recipe, mode in TASKS:
                arms = groups(data, fold, size, mode)
                p, h = train(arms, recipe, mode, seed)
                records.extend(dict(fold=fold, size=size, **r) for r in p)
                diagnostics.extend(dict(fold=fold, size=size, **r) for r in h)
                print(fold, size, seed, recipe, mode, len(h), flush=True)
    return {
        "fold": fold,
        "manifest": manifest(),
        "forecasts": records,
        "checks": diagnostics,
    }


def validate(p, h):
    names = [
        f"{r} {k} {i}"
        for r, mode in TASKS
        for k in (["hard", "fractional"] if mode == JOINT else [mode])
        for i in STEPS
    ] + [BASE]
    expected = pd.MultiIndex.from_product(
        [range(3), SIZES, ARMS, names, SEEDS], names=KEYS + ["seed"]
    )
    actual = p.set_index(KEYS + ["seed"], verify_integrity=True)
    if (
        not expected.sort_values().equals(actual.index.sort_values())
        or not np.isfinite(p[METRICS]).all().all()
    ):
        raise ValueError("Missing predictions")
    if not (
        p.risk365.ge(0)
        & p.risk700.le(1)
        & p.risk365.le(p.risk700)
        & p.days365.between(0, 365 + 1e-8)
        & p.days700.between(0, 700 + 1e-8)
        & p.days700.ge(p.days365 - 1e-8)
    ).all():
        raise ValueError("Unphysical forecasts")
    if (
        len(h) != 360
        or h.duplicated(["fold", "size", "arm", "seed", "recipe", "mode", "step"]).any()
        or h.draw_sha256.str.len().ne(64).any()
    ):
        raise ValueError("Incomplete diagnostics")
    return p.groupby(KEYS, as_index=False)[METRICS].mean()


def lock():
    return {**manifest(), "outputs": {name: stamp(RECORDS / name) for name in FILES}}


def frozen():
    if json.loads((RECORDS / "lock.json").read_text()) != lock():
        raise ValueError("Forecasts or protocol changed")
    a, p, h = [pd.read_csv(RECORDS / k, float_precision="round_trip") for k in FILES]
    pd.testing.assert_frame_equal(
        a, validate(p, h), check_exact=True, check_dtype=False
    )
    return a


def collect(cache, check):
    info = [json.loads((cache / f"conditional-{k}.json").read_text()) for k in range(3)]
    if any(x["fold"] != i or x["manifest"] != manifest() for i, x in enumerate(info)):
        raise ValueError("Wrong refit")
    p, h = [
        pd.DataFrame([r for x in info for r in x[k]]) for k in ["forecasts", "checks"]
    ]
    q = validate(p, h)
    RECORDS.mkdir(exist_ok=True)
    for name, frame in zip(FILES, (q, p, h), strict=True):
        save("conditional/" + name, frame, not check)
    if not check:
        (RECORDS / "lock.json").write_text(
            json.dumps(lock(), sort_keys=True, indent=2) + "\n"
        )
    frozen()
    print(len(q), "arm-level predictions,", len(h), "diagnostic rows")


def run(args):
    os.umask(0o077)
    torch.use_deterministic_algorithms(True)
    torch.set_num_threads(1)
    active.audit(args.wheel)
    data = read_time()
    check_source(data)
    cache = args.cache.resolve()
    if args.fold is None:
        return collect(cache, args.check)
    cache.mkdir(exist_ok=True, parents=True)
    old = manifest()
    result = train_fold(data, args.fold)
    if result["manifest"] != old:
        raise ValueError("Code changed while fitting")
    out = cache / f"conditional-{args.fold}.json"
    raw = json.dumps(result, allow_nan=False, indent=2) + "\n"
    if args.check:
        if out.read_text() != raw:
            raise ValueError("Refit changed")
    else:
        out.write_text(raw)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("wheel", type=Path)
    p.add_argument("cache", type=Path)
    p.add_argument("--fold", type=int, choices=range(3))
    p.add_argument("--check", action="store_true")
    run(p.parse_args())

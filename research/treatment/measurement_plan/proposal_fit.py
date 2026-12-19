"""Refit all arms on exactly the same examples. This module never reads test outcomes."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

from common import HERE, PINS, fingerprint, load
from gemma_features import COLS
from proposal_model import ARMS, SEEDS, TRIAL, summarize, train


def folder(d, split):
    if split == "full":
        return HERE / "extension" / d / "matched"
    if split not in [f"fold_{i}" for i in range(5)]:
        raise ValueError("Split")
    return HERE / "families" / d / split


def features(f):
    x = load(f / "features.csv")
    dev = x.fold.ge(0)
    if (
        x.loc[~dev, "label"].notna().any()
        or not np.isfinite(x.loc[dev, "label"]).all()
        or set(x.loc[dev, "fold"]) != set(range(5))
    ):
        raise ValueError(
            "Test labels must be absent and all development folds complete"
        )
    if (
        set(x.loc[~dev, "family"]) & set(x.loc[dev, "family"])
        or set(x.loc[~dev, "key"]) & set(x.loc[dev, "key"])
        or x.groupby("family").fold.apply(lambda v: v[v >= 0].nunique()).max() != 1
    ):
        raise ValueError("Family crosses folds")
    if not np.isfinite(x[COLS]).all().all():
        raise ValueError("Missing signal")
    return x


def scaled(raw, train):
    mu = raw[train].mean(0)
    sd = raw[train].std(0)
    sd[sd == 0] = 1
    return (raw - mu) / sd, mu, sd


def ranks(x):
    t = rankdata(x, axis=0, method="average")
    t -= t.mean(axis=0)
    norm = np.linalg.norm(t, axis=0)
    return t / np.where(norm == 0, 1, norm)


def screen(x, w, fold, *, initial=False):
    dev = x[x.fold >= 0]
    y = dev.label.to_numpy()
    train = dev.fold.lt(fold).to_numpy()
    test = train if initial else dev.fold.eq(fold).to_numpy()
    z, _, _ = scaled(dev[COLS].to_numpy(), train)
    scores = z[test] @ w.T
    c = ranks(scores).T @ ranks(y[test])
    if not np.isfinite(c).all():
        raise ValueError("Nonfinite correlation")
    return np.argsort(-c, kind="stable"), c, scores, dev.key.to_numpy()[test]


def inputs(f, seed):
    x = features(f)
    draws = np.random.default_rng(seed).uniform(-1, 1, (64, 16))
    order, *_ = screen(x, draws, 3, initial=True)
    ix = order[:24]
    ex = draws[ix]
    saved = load(f / f"proposals_{seed}.csv.gz")
    if not np.array_equal(
        saved.loc[saved.source.eq("starting examples"), COLS].to_numpy(), ex
    ):
        raise ValueError("Example set changed")
    a = json.loads((f / f"training_{seed}.json").read_text())
    last = a["attempts"][-1]
    if (
        a["input"] != fingerprint(f / "features.csv")
        or a["seed"] != seed
        or last["result"] != "completed"
        or a["recipe"] != "unified_v17"
        or a["release"] != "0.18.1"
    ):
        raise ValueError("Unrecognized archived run")
    name = last["order"]
    if name == "original":
        rows = ex
    elif name == "reverse":
        rows = ex[::-1].copy()
    elif name == "draw" or name.startswith("shift "):
        shift = 0 if name == "draw" else int(name.split()[1])
        rows = np.roll(draws[sorted(ix)], -shift, axis=0)
    else:
        raise ValueError("Unrecognized presentation order")
    return x, ex, rows, name, saved


def digest(rows):
    return hashlib.sha256(np.ascontiguousarray(rows, dtype="<f8").tobytes()).hexdigest()


def positive(directory):
    return [
        json.loads((directory / f"{arm}-{seed}.json").read_text())
        for arm in TRIAL
        for seed in SEEDS
    ]


def jobs(extra):
    arms = [*ARMS] + ([extra] if extra else [])
    return [
        (d, split, seed, arm)
        for split in ["full", *[f"fold_{j}" for j in range(5)]]
        for seed in SEEDS
        for d in PINS
        for arm in arms
    ]


def refit(d, split, seed, arm):
    f = folder(d, split)
    _, _, rows, name, saved = inputs(f, seed)
    r = train(rows, seed, arm)
    r.update(study=d, split=split, order=name, examples=digest(rows))
    if arm == "v17-tanh":
        for step in r["steps"]:
            if step["step"] == 0:
                continue
            old = saved.loc[saved.source.eq(str(step["step"])), COLS].to_numpy()
            if not np.array_equal(old, np.array(step["raw"])):
                raise ValueError("Different v17 proposals at step " + str(step["step"]))
    return r


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path)
    p.add_argument("--worker", type=int, default=0)
    p.add_argument("--workers", type=int, default=1)
    p.add_argument("--verify-inputs", action="store_true")
    p.add_argument("--resume", action="store_true")
    args = p.parse_args()
    if not 0 <= args.worker < args.workers:
        p.error("Workers are numbered from zero")
    if args.verify_inputs:
        for d, split, seed, arm in jobs(None):
            if arm == "v17-tanh":
                inputs(folder(d, split), seed)
                print(d, split, seed, flush=True)
        return
    extra = summarize(positive(args.directory / "positive"))
    out = args.directory / "fits"
    out.mkdir(parents=True, exist_ok=True)
    for i, (d, split, seed, arm) in enumerate(jobs(extra)):
        if i % args.workers != args.worker:
            continue
        path = out / f"{d}-{split}-{seed}-{arm}.json"
        if args.resume and path.exists():
            continue
        r = refit(d, split, seed, arm)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(r, allow_nan=False) + "\n")
        tmp.replace(path)
        print(
            i,
            d,
            split,
            seed,
            arm,
            r["status"],
            r.get("failed_at", 1200),
            round(r["steps"][-1]["spread"], 6),
            flush=True,
        )


if __name__ == "__main__":
    main()

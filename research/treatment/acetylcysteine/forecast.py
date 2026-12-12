"""Forecast the timing of treated attacks using the shared ALZ participant model."""

import argparse
import hashlib
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from survival import ARMS, HORIZONS, SHA, km, metrics, read_time, save, training

sys.path.insert(0, str(Path(os.environ["AD"]) / "research/treatment/monitoring"))
from fit import (
    HARNESS,
    SPEC_HASH,
    STEPS,
    ConditionalPGAN,
    TrainingSettings,
    checkpoint,
    config,
    generate,
    seeded_cpu_rng,
    validate_rates,
)
from participants import digest

SIZES = ("full", "half")
BASE = ("arm", "pooled", "smooth", "exponential")


def weight(x, arm):
    return np.exp(-np.square((x - arm) / 0.6) / 2)


def arm_metrics(data, arm):
    group = data[data.arm == arm]
    if group.empty or sum(group.day) == 0:
        raise ValueError("No time at risk")
    lam = group.event.sum() / group.day.sum()
    s = {}
    for t in HORIZONS:
        r = -np.expm1(-lam * t)
        s[f"days{t}"] = r / lam if lam > 0 else t
        s[f"risk{t}"] = r
    return {
        "arm": metrics(km(group.day, group.event)),
        "pooled": metrics(km(data.day, data.event)),
        "smooth": metrics(
            km(data.day, data.event, weight((data.arm - arm) / data.arm.std(ddof=0), 0))
        ),
        "exponential": s,
    }


def decode(raw, mu, sd):
    x = raw * sd + mu
    if not np.isfinite(x).all() or x.shape != (4096, 3):
        raise ValueError("Invalid draw")
    day = np.maximum(0, np.rint(x[:, 1])).astype(int)
    flag = (x[:, 2] >= 0.5).astype(int)
    estimates = {}
    for a in range(2):
        q = (a - mu[0]) / sd[0]
        estimates[a] = metrics(km(day, flag, weight(raw[:, 0], q)))
    return estimates, x


def fit(training_data, fold, size, seed, train, cfg, inspect=None):
    mat = training_data[["arm", "day", "event"]].to_numpy(dtype=float)
    mu, sd = mat.mean(0), mat.std(0)
    if min(sd) <= 0 or not np.isfinite(mat).all():
        raise ValueError("Degenerate training data")
    joint = (mat - mu) / sd
    cache = Path(os.environ["NAC"]) / "private" / f"{fold}-{size}-{seed}"
    signature = hashlib.sha256(
        (
            SHA
            + HARNESS
            + SPEC_HASH
            + str(cfg)
            + str(fold)
            + size
            + str(seed)
            + digest(training_data.row)
            + digest(joint)
        ).encode()
    ).hexdigest()
    if train:
        cache.mkdir(parents=True, mode=0o700, exist_ok=True)
    elif not cache.is_dir():
        raise FileNotFoundError("Use --train in a local data directory first")
    opts = cfg["variants"]["primary"].copy()
    lr = opts.pop("lr")
    settings = TrainingSettings(**cfg["settings"], **opts)
    checks = []
    out = {}
    with seeded_cpu_rng(seed):
        model = ConditionalPGAN(
            3, 1, seed, recipe_name=cfg["recipe"], learning_rate=lr, settings=settings
        )
        validate_rates(model)

        def measure(step):
            if step not in STEPS:
                return
            checkpoint(model, cache, step, signature + f":{step}", train)
            raw = generate(model, seed, cfg)
            out[step], value = decode(raw, mu, sd)
            if inspect is not None:
                inspect(step, raw, value, mu, sd)
            days = value[:, 1]
            checks.append(
                {
                    "fold": fold,
                    "size": size,
                    "people": len(mat),
                    "seed": seed,
                    "step": step,
                    "release": cfg["release"],
                    "training": signature,
                    "draw": digest(raw),
                    "below_zero": float((days < 0).mean()),
                    "above_max": float((days > mat[:, 1].max()).mean()),
                    "past_two_years": float((days > 730).mean()),
                }
            )
            print(fold, size, seed, step, flush=True)

        complete = all((cache / f"{step}.npz").is_file() for step in STEPS)
        if train and not complete:
            model.fit(
                joint,
                np.zeros(len(joint), int),
                cfg["updates"],
                min_condition_rows=2,
                after_step=measure,
            )
            if model.trainer.completed_steps != cfg["updates"]:
                raise ValueError("Incorrect budget")
            validate_rates(model)
        else:
            train = False
            for step in STEPS:
                measure(step)
    if tuple(out) != STEPS:
        raise ValueError("Incomplete curve")
    return out, checks


def predictions(data, folds, train, write):
    torch.set_num_threads(1)
    cfg = config()
    rows = []
    checks = []
    for f in folds:
        for size in SIZES:
            fitdata = training(data, f, size)
            run = []
            for seed in cfg["seeds"]:
                one, details = fit(fitdata, f, size, seed, train, cfg)
                run.append(one)
                checks.extend(details)
            for a, label in enumerate(ARMS):
                base = {"fold": f, "size": size, "people": len(fitdata), "arm": label}
                for name, measures in arm_metrics(fitdata, a).items():
                    rows.append({**base, "method": name, "step": 0, **measures})
                for step in STEPS:
                    estimates = [r[step][a] for r in run]
                    rows.append(
                        {
                            **base,
                            "method": "ParticleGAN",
                            "step": step,
                            **pd.DataFrame(estimates).mean().to_dict(),
                        }
                    )
    if sorted(folds) == list(range(3)):
        if len(checks) != 36 or len(rows) != 84:
            raise ValueError("Incomplete forecasts")
        save("forecasts.csv", pd.DataFrame(rows), write)
        save("fit_checks.csv", pd.DataFrame(checks), write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--train", action="store_true")
    p.add_argument("--write", action="store_true")
    p.add_argument("--fold", choices=range(3), type=int)
    args = p.parse_args()
    if args.write and args.fold is not None:
        p.error("Write from complete replay only")
    predictions(
        read_time(),
        range(3) if args.fold is None else [args.fold],
        args.train,
        args.write,
    )

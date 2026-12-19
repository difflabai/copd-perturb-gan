"""One deterministic ParticleGAN fit per registered disease, search and seed."""

import argparse
import json
from pathlib import Path

import numpy as np

import matching_inputs as mi
import matching_pairs as mp
import proposal_fit as pf
import proposal_freeze as prev
import proposal_model as pm
from common import PINS, load

SEARCHES = ("lines", "rows", "pairs", "fitted")
GAN = "ParticleGAN"
BYPASS = "Without CellGemma"
DIRECT = "Pair fit"
RHOS = SEARCHES[:2]


def accuracy(batch, w):
    x, y, weights, _ = batch
    al, ah, bl, bh = x
    margin = np.minimum(al @ w.T, ah @ w.T) - np.minimum(bl @ w.T, bh @ w.T)
    if not np.isfinite(margin).all():
        raise ValueError("Invalid comparison")
    credit = 0.5 + 0.5 * y[:, None] * np.sign(margin)
    return weights @ credit


def fitted(batch, seed=None):
    x, y, w, families = batch
    al, ah, bl, bh = x
    diff = np.minimum(al, ah) - np.minimum(bl, bh)
    names, ids = np.unique(families.reshape(-1), return_inverse=True)
    ids = ids.reshape(families.shape)
    if seed is None:
        samples = np.ones((1, len(names)))
    else:
        samples = np.random.default_rng(seed + 100).exponential(size=(24, len(names)))
    result = []
    for row in samples:
        weight = w * np.prod(row[ids], axis=1)
        weight /= weight.sum()
        g = diff.T * weight
        b = np.linalg.solve(g @ diff + 0.1 * np.eye(diff.shape[1]), g @ y)
        size = np.max(np.abs(b))
        if not np.isfinite(size) or size <= 0:
            raise ValueError("No fitted direction")
        result.append(b / size)
    return np.array(result)


def order(d, seed, ex):
    names = load(pm.ROOT / "completion.csv")
    selected = names[
        names.study.eq(d)
        & names.split.eq("full")
        & names.seed.eq(seed)
        & names.arm.eq(prev.LINEAR)
    ]
    if len(selected) != 1:
        raise ValueError("Prior order")
    name = selected.order.item()
    if name == "original":
        return name, ex
    if name == "reverse":
        return name, ex[::-1].copy()
    raise ValueError("Unexpected order")


def prepare(d, search):
    x, test = mi.inputs(d, restored=search == "lines")
    data = None if search in RHOS else dict(mp.panels(d, x))
    return x, test, data


def score(x, data, stage, w):
    if data is None:
        return pf.screen(
            x, w, 4 if stage == "choose" else 3, initial=stage == "examples"
        )[1]
    return accuracy(data[stage], w)


def examples(x, data, search, seed):
    if search == "fitted":
        return fitted(data["examples"], seed)
    draws = np.random.default_rng(seed).uniform(-1, 1, (64, 16))
    s = score(x, data, "examples", draws)
    return draws[np.argsort(-s, kind="stable")[:24]]


def choice(x, data, w):
    if (
        len(w) not in (1, 24)
        or w.shape[1:] != (16,)
        or not np.isfinite(w).all()
        or np.abs(w).max() > 1
    ):
        raise ValueError("Wrong budget or range")
    s = score(x, data, "keep", w)
    keep = np.argsort(-s, kind="stable")[:4]
    v = score(x, data, "choose", w[keep])
    best = int(keep[np.argmax(v)])
    return w[best], {
        "index": best,
        "kept": "|".join(map(str, keep)),
        "mean_keep": s.mean(),
        "best_keep": s.max(),
        "best_choose": v.max(),
    }


def controls(ex, init, seed):
    mu = ex.mean(0)
    return {
        "Starting examples": ex,
        "Example mean": mu[None, :],
        "Uniform": np.random.default_rng(seed + 14).uniform(-1, 1, (24, 16)),
        "Gaussian": (
            mu
            + np.random.default_rng(seed + 13).standard_normal((24, 24))
            @ (ex - mu)
            / np.sqrt(23)
        ).clip(-1, 1),
        "Untrained": init.clip(-1, 1),
    }


def job(d, search, seed):
    return f"{d}-{search}-{seed}.json"


def run(d, search, seed, path):
    file = path / job(d, search, seed)
    if file.exists():
        raise FileExistsError("Do not overwrite a completed fit")
    x, _, data = prepare(d, search)
    ex = examples(x, data, search, seed)
    name, train = order(d, seed, ex)
    result = pm.train(train, seed, prev.LINEAR)
    result.update(study=d, search=search, order=name, examples=pf.digest(train))
    path.mkdir(parents=True, exist_ok=True)
    with file.open("x") as out:
        json.dump(result, out, sort_keys=True, allow_nan=False)
    print(file.name, result["status"], result.get("failed_at", ""))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("disease", choices=PINS)
    p.add_argument("search", choices=SEARCHES)
    p.add_argument("seed", type=int, choices=pm.SEEDS)
    p.add_argument("directory", type=Path)
    opt = p.parse_args()
    run(opt.disease, opt.search, opt.seed, opt.directory)

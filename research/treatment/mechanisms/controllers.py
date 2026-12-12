"""Search on training families. Write selected policies before any external scoring."""

import argparse
import itertools

import numpy as np
import pandas as pd

from enrol import PROJECTS, save
from forecast import MAIN, SLOTS
from preferences import ALL, BASIC, folder, get
from propose import (
    CHECKPOINTS,
    DIM,
    DRAW,
    KEEP,
    POPULATION,
    SEEDS,
    SHORT,
    gaussian,
    propose,
)

SEED = "Initial draw"
RANDOM = "Fresh uniform"
NORMAL = "Gaussian"
AVERAGE = "Elite mean"
RIDGE = "Supervised ridge"
LINKED = "Fixed linked"
PRIMARY = "ParticleGAN 20 at 1200"
ELIGIBLE = (PRIMARY, RANDOM, NORMAL, SEED, AVERAGE, RIDGE, LINKED)
DEPLOY = "Development winner"


def method(keep, step):
    return f"ParticleGAN {keep} at {step}"


def greedy(pool, w):
    w = np.asarray(w, dtype=np.float64)
    if w.shape != (DIM,) or not np.isfinite(w).all():
        raise ValueError("Preferences")
    base = pool.x @ w[:-1]
    if not np.isfinite(base).all():
        raise ValueError("Nonfinite scores")
    similar = np.zeros(len(pool.key))
    choices = []
    for step in range(SLOTS):
        # Keys in the pool are in ascending order. np.argmax picks the first tied maximum.
        i = int(np.argmax(base + w[-1] * similar))
        choices.append(i)
        base[i] = -np.inf
        similar = np.maximum(similar, pool.fp[i])
    if len(set(choices)) != SLOTS:
        raise ValueError("Duplicate choice")
    return np.asarray(choices)


def evaluate(pool, w):
    if pool.y is None:
        raise ValueError("Only development labels")
    picks = greedy(pool, w)
    z = pool.y[picks]
    return {
        "hits": int((z > pool.cutoff).sum()),
        "average": float(z.mean()),
        "selected": " ".join(pool.key[picks]),
    }


def best(report):
    return sorted(report, key=lambda i: (-report[i]["hits"], -report[i]["average"], i))


def supervised(p):
    if p.y is None:
        raise ValueError("Missing labels")
    x = p.x - p.x.mean(0)
    w = np.linalg.solve(x.T @ x + np.eye(x.shape[1]), x.T @ (p.y - p.y.mean()))
    return np.r_[w, 0.0]


def grow(a, seed, train, retained, write):
    path = a / ("draws-" + str(seed) + ".csv")
    if train:
        all_draws = []
        for n in KEEP:
            for step, p in propose(retained[:n], seed).items():
                f = pd.DataFrame(p, columns=ALL)
                all_draws.append(f.assign(keep=n, step=step, index=np.arange(DRAW)))
        save(path, pd.concat(all_draws, ignore_index=True), write)
    t = pd.read_csv(path, float_precision="round_trip")
    if len(t) != DRAW * len(CHECKPOINTS) * len(KEEP) or not np.isfinite(t.values).all():
        raise ValueError("Draw count")
    out = {}
    for n, step in itertools.product(KEEP, CHECKPOINTS):
        s = t.loc[(t.keep == n) & (t.step == step)].set_index(
            "index", verify_integrity=True
        )
        if s.index.to_list() != list(range(DRAW)):
            raise ValueError("Order")
        u = s[list(ALL)].to_numpy()
        if (abs(u) > 1).any():
            raise ValueError("Generator range")
        if train:
            np.testing.assert_array_equal(u, all_draws[len(out)][list(ALL)].to_numpy())
        out[method(n, step)] = u
    return out


def summarize(rules, scores, retained):
    """Record collapse in preferences and in choices, which need not agree."""
    counts = pd.Series([v["selected"] for v in scores.values()])
    picks = [set(s.split()) for s in counts]
    nearest = np.linalg.norm(rules[:, None] - retained[None, :, :], axis=2).min(axis=1)
    return {
        "n": len(rules),
        "distinct_weights": len(np.unique(rules, axis=0)),
        "mean_sd": rules.std(0).mean(),
        "minimum_distance_to_elite": nearest.min(),
        "median_distance_to_elite": np.median(nearest),
        "distinct_sets": len({tuple(sorted(p)) for p in picks}),
        "distinct_lists": counts.nunique(),
        "compounds": len(set.union(*picks)),
        "mean_overlap": np.mean(
            [len(l & r) for l, r in itertools.combinations(picks, 2)]
        ),
        "mean_hits": np.mean([s["hits"] for s in scores.values()]),
        "mean_opposition": np.mean([s["average"] for s in scores.values()]),
    }


def run(d, seed, train, write):
    initial, screen, select = (get(d, part) for part in ("initial", "screen", "select"))
    if (
        set(initial.key) & set(screen.key)
        or set(initial.key) & set(select.key)
        or set(screen.key) & set(select.key)
        or len({p.cutoff for p in (initial, screen, select)}) != 1
    ):
        raise ValueError("Overlapping groups or threshold change")
    a = folder(d)
    rng = np.random.default_rng(seed)
    start = rng.uniform(-1, 1, size=(POPULATION, DIM))
    first = {i: evaluate(initial, w) for i, w in enumerate(start)}
    order = best(first)
    elites = start[order[: max(KEEP)]]
    if len(order) != POPULATION or start.shape != (POPULATION, 16):
        raise ValueError("Population")
    archive = []
    choices = []
    diagnostics = []

    def register(stage, model, weights, results, retained):
        for j, z in results.items():
            archive.append(
                dict(
                    stage=stage,
                    method=model,
                    index=j,
                    **z,
                    retained=j in retained,
                    **dict(zip(ALL, weights[j], strict=True)),
                )
            )

    register("initial", SEED, start, first, order[: KEEP[0]])
    draws = grow(a, seed, train, elites, write)
    draws[RANDOM] = rng.uniform(-1, 1, size=(DRAW, DIM))
    draws[NORMAL] = gaussian(elites[: KEEP[0]], seed)
    finalists = {SEED: {i: start[i] for i in order[:SHORT]}}
    for name, u in draws.items():
        z = {i: evaluate(screen, w) for i, w in enumerate(u)}
        wins = best(z)[:SHORT]
        register("screen", name, u, z, wins)
        diagnostics.append(
            dict(
                method=name,
                **summarize(
                    u,
                    z,
                    elites[
                        : KEEP[1] if name.startswith("ParticleGAN 24 ") else KEEP[0]
                    ],
                ),
            )
        )
        finalists[name] = {i: u[i] for i in wins}
    fixed = np.zeros(DIM)
    fixed[BASIC.index(MAIN)] = 1
    finalists[RIDGE] = {0: supervised(initial)}
    finalists[LINKED] = {0: fixed}
    finalists[AVERAGE] = {0: elites[: KEEP[0]].mean(axis=0)}
    for name, u in finalists.items():
        z = {i: evaluate(select, w) for i, w in u.items()}
        win = best(z)[0]
        register("selection", name, u, z, [win])
        choices.append(
            dict(
                method=name, index=win, **z[win], **dict(zip(ALL, u[win], strict=True))
            )
        )
    winners = pd.DataFrame(choices)
    winning = (
        winners.loc[winners.method.isin(ELIGIBLE)]
        .sort_values(["hits", "average", "method"], ascending=[False, False, True])
        .iloc[0]
    )
    winners["deployed"] = winners.method == winning.method
    print(
        d, seed, "development selection", winning.method, int(winning.hits), flush=True
    )
    for name, table in [
        ("audit", pd.DataFrame(archive)),
        ("diversity", pd.DataFrame(diagnostics)),
        ("policies", winners),
    ]:
        save(a / f"{name}-{seed}.csv", table, write)
    # A replay cannot silently replace an input draw or change a selected coefficient.
    saved = pd.read_csv(a / f"policies-{seed}.csv", float_precision="round_trip")
    np.testing.assert_array_equal(saved[list(ALL)], winners[list(ALL)])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    p.add_argument("--train", action="store_true")
    p.add_argument("--project", nargs="+", choices=PROJECTS)
    p.add_argument("--seed", nargs="+", choices=SEEDS, type=int)
    a = p.parse_args()
    for d in a.project or PROJECTS:
        for seed in a.seed or SEEDS:
            run(d, seed, a.train, a.write)

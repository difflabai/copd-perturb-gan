"""Freeze ten decisions per retained controller without reading any external response."""

import argparse
import json

import numpy as np
import pandas as pd

from controllers import (
    AVERAGE,
    DEPLOY,
    ELIGIBLE,
    LINKED,
    NORMAL,
    PRIMARY,
    RANDOM,
    RIDGE,
    SEED,
    greedy,
    method,
)
from enrol import CELL, PROJECTS, loaded, place, save
from forecast import BASE, FP, MAIN, OBS, SLOTS, THREE, TITLE
from preferences import ALL, folder, get
from propose import CHECKPOINTS, KEEP, SEEDS
from variation import variants

ROUND = "2026-12-12-search"
REMOVED = "State removed"
SWAPPED = "Measured state substitution"
HARD = (RANDOM, NORMAL, SEED, RIDGE, AVERAGE)
FIXED = (MAIN, OBS, FP, BASE, THREE)
WINNERS = {method(n, c) for n in KEEP for c in CHECKPOINTS} | set(ELIGIBLE)


def area(d):
    return place(d).parents[1] / "rounds" / ROUND


def label(k, seed):
    return k if seed == SEEDS[0] else k + " (seed " + str(seed) + ")"


def winner_data(d, seed):
    f = pd.read_csv(folder(d) / f"policies-{seed}.csv", float_precision="round_trip")
    if (
        set(f.method) != WINNERS
        or not f.method.is_unique
        or f.deployed.dtype != bool
        or f.deployed.sum() != 1
    ):
        raise ValueError("Unfrozen rule")
    eligible = f[f.method.isin(ELIGIBLE)].sort_values(
        ["hits", "average", "method"], ascending=[False, False, True]
    )
    chosen = eligible.iloc[0].method
    if chosen != f.loc[f.deployed, "method"].item():
        raise ValueError("Wrong deployment")
    positions = f.set_index("method")[list(ALL)]
    return {k: w.to_numpy(dtype=np.float64) for k, w in positions.iterrows()}, chosen


def choices(d):
    pool = get(d, "external")
    if pool.y is not None:
        raise ValueError("External outcome")
    t = loaded(d)
    pd.testing.assert_index_equal(
        pd.Index(t.loc[t.test, "key"], name=None).rename(None), pd.Index(pool.key)
    )
    baseline = json.loads(
        (area(d).parent / "2026-12-12-family-transfer" / "picks.json").read_text()
    )
    picks = {k: baseline[k] for k in FIXED}
    info = t.set_index("key")
    log = []
    for seed in SEEDS:
        weights, chosen = winner_data(d, seed)
        weights.update(variants(d, seed))
        trials = {k: (pool, w) for k, w in weights.items()}
        for k, version in [(REMOVED, "zero"), (SWAPPED, "observed")]:
            trials[k] = (pool.version(version), weights[PRIMARY])
        trials[DEPLOY] = trials[chosen]
        for k, (source, w) in trials.items():
            ix = greedy(source, w)
            ids = pool.key[ix].tolist()
            if k == LINKED:
                if ids != picks[MAIN]:
                    raise ValueError("Changed fixed comparator")
                continue
            name = label(k, seed)
            if name in picks:
                raise ValueError("Duplicate label")
            picks[name] = ids
            for j, x in enumerate(ix):
                penalties = 0.0 if not j else float(source.fp[x, ix[:j]].max())
                inputs = np.r_[source.x[x], penalties]
                parts = inputs * w
                log.append(
                    dict(
                        method=name,
                        rule=chosen if k == DEPLOY else k,
                        seed=seed,
                        slot=j + 1,
                        key=pool.key[x],
                        compound=info.at[pool.key[x], "name"],
                        family=info.at[pool.key[x], "family"],
                        score=parts.sum(),
                        **dict(zip(ALL, parts, strict=True)),
                    )
                )
        if (
            picks[label(DEPLOY, seed)]
            != picks[MAIN if chosen == LINKED else label(chosen, seed)]
        ):
            raise ValueError("Selector inconsistency")
    if any(
        len(keys) != SLOTS or len(set(keys)) != SLOTS or set(keys) - set(pool.key)
        for keys in picks.values()
    ):
        raise ValueError("Invalid list")
    return pool, picks, pd.DataFrame(log)


def freeze(d, write):
    ext, picks, log = choices(d)
    save(folder(d) / "contributions.csv", log, write)
    save(area(d) / "picks.json", picks, write)
    save(
        area(d) / "round.json",
        {
            "title": TITLE[d] + " · ParticleGAN decision weights",
            "endpoint": f"Same RNA outcome as the family test. Opposition above {ext.cutoff:.6f} at 24 h in {CELL[d]} at 10 µM. Full precision in forecast.csv.",
            "design": f"Retrospective. One fixed set of 16 preferences per rule. Ten slots among {len(ext.key)} reserved drugs. Identical family holdout to the RNA test, no independent replication.",
            "source": "research/treatment/mechanisms/SEARCH.md",
        },
        write,
    )
    print(
        d,
        len(picks),
        "rules",
        len(set().union(*map(set, picks.values()))),
        "compounds",
        flush=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--project", choices=PROJECTS, nargs="+")
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    for d in a.project or PROJECTS:
        freeze(d, a.write)

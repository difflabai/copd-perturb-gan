"""Two secondary checks of dispersion using training examples only."""

import argparse

import numpy as np
import pandas as pd
from particlegan import GANTrainer, get_recipe, init
from torch import nn

from controllers import PRIMARY, best, evaluate, grow, summarize
from enrol import PROJECTS, save
from preferences import ALL, folder, get
from propose import (
    DIM,
    DRAW,
    KEEP,
    POPULATION,
    SEEDS,
    SHORT,
    check,
    configuration,
    propose,
)

CONFIG = "Controller settings"
EXPAND = "Restore variation"


def alternate(seed):
    r = get_recipe(
        configuration()["recipe"],
        total_steps=1200,
        num_particles=256,
        batch_size=128,
        z_dim=12,
    )
    modules = []
    for n, m in [(r.z_dim, DIM), (DIM, 1)]:
        layers = [nn.Linear(n, 64), nn.LeakyReLU(negative_slope=0.2), nn.Linear(64, m)]
        if m == DIM:
            layers.append(nn.Tanh())
        modules.append(
            init.deterministic_orthogonal_(nn.Sequential(*layers), seed=seed)
        )
    prior = init.deterministic_orthogonal_(r.make_prior(), seed=seed)
    return GANTrainer(r, *modules, prior=prior, seed=seed), r.batch_size


def spread(draws, elite):
    e = check(elite, KEEP[0])
    u = check(draws, DRAW)
    sd = u.std(0)
    s = np.divide(e.std(0), sd, out=np.zeros(DIM), where=sd >= 1e-8)
    return (e.mean(0) + (u - u.mean(0)) * s).clip(-1, 1)


def start(d, seed):
    p = get(d, "initial")
    w = np.random.default_rng(seed).uniform(-1, 1, size=(POPULATION, DIM))
    order = best({i: evaluate(p, v) for i, v in enumerate(w)})
    return w[order[: KEEP[0]]]


def exposure(d, seed, train, write):
    f = folder(d)
    elite = start(d, seed)
    p = f / f"alternate-{seed}.csv"
    if train:
        x = propose(elite, seed, (1200,), builder=alternate)[1200]
        save(p, pd.DataFrame(x, columns=ALL), write)
    out = check(
        pd.read_csv(p, float_precision="round_trip")[list(ALL)].to_numpy(), DRAW
    )
    if train:
        np.testing.assert_array_equal(out, x)
    return elite, out


def variants(d, seed):
    table = pd.read_csv(
        folder(d) / f"alternatives-{seed}.csv", float_precision="round_trip"
    ).set_index("method", verify_integrity=True)
    if set(table.index) != {CONFIG, EXPAND}:
        raise ValueError("Checks")
    return {k: v[list(ALL)].to_numpy(dtype=np.float64) for k, v in table.iterrows()}


def run(d, seed, train, write, only):
    elite, secondary = exposure(d, seed, train, write)
    if only:
        return
    f = folder(d)
    raw = grow(f, seed, False, elite, False)[PRIMARY]
    dev = get(d, "screen")
    reserve = get(d, "select")
    results = []
    diagnostics = []
    audit = []
    for method, w in [(CONFIG, secondary), (EXPAND, spread(raw, elite))]:
        report = {i: evaluate(dev, row) for i, row in enumerate(w)}
        diagnostics.append(dict(method=method, **summarize(w, report, elite)))
        retained = best(report)[:SHORT]
        evaluated = {i: evaluate(reserve, w[i]) for i in retained}
        idx = best(evaluated)[0]
        for stage, table in [("screen", report), ("selection", evaluated)]:
            for i, r in table.items():
                audit.append(
                    dict(
                        stage=stage,
                        method=method,
                        index=i,
                        **r,
                        **dict(zip(ALL, w[i], strict=True)),
                    )
                )
        results.append(
            dict(
                method=method,
                index=idx,
                **evaluated[idx],
                **dict(zip(ALL, w[idx], strict=True)),
            )
        )
    for name, table in [
        ("alternatives", results),
        ("alternative-audit", audit),
        ("alternative-diversity", diagnostics),
    ]:
        save(f / f"{name}-{seed}.csv", pd.DataFrame(table), write)
    np.testing.assert_array_equal(
        np.stack(list(variants(d, seed).values())), pd.DataFrame(results)[list(ALL)]
    )
    print(d, seed, [(a["method"], a["distinct_sets"]) for a in diagnostics])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--train", action="store_true")
    p.add_argument("--write", action="store_true")
    p.add_argument("--only", action="store_true")
    p.add_argument("--project", nargs="+", choices=PROJECTS)
    p.add_argument("--seed", nargs="+", choices=SEEDS, type=int)
    a = p.parse_args()
    for d in a.project or PROJECTS:
        for seed in a.seed or SEEDS:
            run(d, seed, a.train, a.write, a.only)

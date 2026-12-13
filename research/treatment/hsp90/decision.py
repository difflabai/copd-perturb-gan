"""Refit chemistry-to-RNA and learn decision preferences without the HSP90 families."""

import argparse
import os

import numpy as np
import pandas as pd

# isort: off
from airway_input import HERE, CORE, ROUND, save
from enrol import CACHE, catalogue, loaded
from responses import raw, average, opposition
from forecast import (
    MEAN,
    MAIN,
    OBS,
    FP,
    FULL,
    chemical,
    language,
    predict,
    threshold,
    regression,
    cosine,
    bits_kernel,
    tensor_digest,
)
from preferences import ALL, Pool, coordinates, split, generate
from controllers import (
    PRIMARY,
    AVERAGE,
    NORMAL,
    RANDOM,
    RIDGE,
    SEED,
    greedy,
    best,
    evaluate,
    supervised,
)
from propose import gaussian, build
from variation import alternate
from v17 import configuration
import numeric
# isort: on

GEL = "CHEMBL278315"
PAIR = ("CHEMBL252164", "CHEMBL467399")
TARGETS = {GEL, *PAIR, "CHEMBL2103879", "CHEMBL109480", "CHEMBL200102", "CHEMBL399530"}
SEEDS = (22, 251)
FIXED = tuple(FULL)
STEADY = "ParticleGAN 24 at 1200"
GAME = "Controller settings"
NO = "State removed"
SWAP = "Measured state substitution"
OTHERS = (AVERAGE, NORMAL, RANDOM, RIDGE, SEED)
BENCH = (MAIN, OBS, FP, AVERAGE, NORMAL, RANDOM, RIDGE, SEED)


def panel():
    t = loaded("copd")
    mapping = pd.read_csv(CORE / "signatures.csv", keep_default_na=False)
    lib = catalogue.read("compoundinfo_beta.txt")
    targets = lib[lib.target.str.upper().str.contains("HSP90")].pert_id.unique()
    if set(mapping[mapping.pert_id.isin(targets)].key) != TARGETS:
        raise ValueError("Changed target annotation")
    families = t.family[t.key.isin(TARGETS)]
    a = split(t)
    z = t.copy()
    z["prior_test"] = z.test
    z.loc[z.family.isin(families), "test"] = True
    if (
        set(z.loc[z.test & ~z.prior_test, "key"]) != TARGETS - set(t.key[t.test])
        or z.test.sum() != 260
    ):
        raise ValueError("Family graph changed")
    parts = {k: ix[~z.test.iloc[ix].values] for k, ix in a.items() if k != "external"}
    parts["external"] = np.flatnonzero(z.test)
    if not np.array_equal(
        np.sort(np.concatenate(list(parts.values()))), np.arange(len(t))
    ):
        raise ValueError("Incomplete family exclusion")
    if sum(z.family.iloc[ix].nunique() for ix in parts.values()) != z.family.nunique():
        raise ValueError("Family leakage")
    return z, parts


def setup():
    configuration()
    z, parts = panel()
    m, v = raw(False)
    meta = m["copd"]
    train = np.flatnonzero(~z.test)
    where = meta.key.isin(z.iloc[train].key)
    records = meta[where]
    profiles = v.loc[records.sig_id]
    y = average(profiles, records, z.key, "target")
    if (
        not np.isnan(y[z.test]).all()
        or not np.isfinite(y[~z.test]).all()
        or set(records.key) & TARGETS
    ):
        raise ValueError("Test response")
    axis = pd.read_csv(
        HERE / "challenge.csv",
        float_precision="round_trip",
        keep_default_na=False,
        na_values=[""],
    )
    np.testing.assert_array_equal(v.columns, axis.gene)
    data = chemical("copd", z)
    data.update(language("copd", z))
    return z, parts, y, axis.il13_minus_vehicle.to_numpy(), data


def final_pool(z, y, axis, data):
    train, test = [np.flatnonzero(z.test == flag) for flag in (False, True)]
    truth = opposition(y[train], axis)
    cut = threshold(truth)
    pred = predict(data, z, train, test, y[train])
    if set(pred) != set(FULL):
        raise ValueError("Missing method")
    scores = {k: opposition(v, axis) for k, v in pred.items()}
    fp = bits_kernel(data["fingerprint"])
    x = coordinates(scores, scores[MEAN][:, None], fp[np.ix_(test, train)], truth, cut)
    direct = regression(cosine(data["direct"], train), train, test, y[train])
    observed = np.tanh(10 * (opposition(direct, axis) - scores[MEAN]))
    q = z.iloc[test][["key", "name", "family", "prior_test"]].copy()
    p = Pool(q.key.to_numpy(dtype=str), x, fp[np.ix_(test, test)], observed, None, cut)
    for name in FULL:
        q[name] = scores[name]
    return p, q.reset_index(drop=True), pred


def label(method, seed):
    return method if seed == 22 else method + " (seed 251)"


def score_weights(pool, w):
    return {i: evaluate(pool, x) for i, x in enumerate(w)}


def policy(seed, stages, test, train, write):
    dev = stages["initial"]
    rng = np.random.default_rng(seed)
    start = rng.uniform(-1, 1, (64, 16))
    initial = score_weights(dev, start)
    order = best(initial)
    elite = start[order[:20]]
    draws = {RANDOM: rng.uniform(-1, 1, (24, 16)), NORMAL: gaussian(elite, seed)}
    store = []
    for method, builder, keep in [
        (PRIMARY, build, 20),
        (STEADY, build, 24),
        (GAME, alternate, 20),
    ]:
        examples = start[order[:keep]]
        if train:
            val = numeric.run(method, examples, seed, builder, write)
            if val is None:
                continue
        elif numeric.omitted(method, seed):
            continue
        else:
            table = pd.read_csv(HERE / "draws.csv", float_precision="round_trip")
            subset = table[(table.method == method) & (table.seed == seed)]
            if len(subset) != 24 or subset.hash.unique().tolist() != [
                tensor_digest(examples)
            ]:
                raise ValueError("Generator examples changed")
            val = subset[list(ALL)].to_numpy()
        if (
            val.shape != (24, 16)
            or np.max(np.abs(val)) > 1
            or not np.isfinite(val).all()
        ):
            raise ValueError("Generator bounds")
        draws[method] = val
        store.extend(
            dict(
                seed=seed,
                method=method,
                index=i,
                hash=tensor_digest(examples),
                **dict(zip(ALL, v, strict=True)),
            )
            for i, v in enumerate(val)
        )
    shortlist = {
        SEED: {i: start[i] for i in order[:4]},
        AVERAGE: {0: elite.mean(0)},
        RIDGE: {0: supervised(dev)},
    }
    stats = []
    for name, w in draws.items():
        report = score_weights(stages["screen"], w)
        shortlist[name] = {i: w[i] for i in best(report)[:4]}
        stats.append(
            {
                "seed": seed,
                "method": name,
                "weights": len(np.unique(w, axis=0)),
                "sets": len(
                    {tuple(sorted(r["selected"].split())) for r in report.values()}
                ),
                "lists": len({r["selected"] for r in report.values()}),
            }
        )
    choices = {}
    log = []
    weights = {}
    for name, short in shortlist.items():
        r = {i: evaluate(stages["select"], x) for i, x in short.items()}
        j = best(r)[0]
        weights[name] = short[j]
        log.append(
            dict(
                seed=seed,
                method=name,
                index=j,
                **r[j],
                **dict(zip(ALL, short[j], strict=True)),
            )
        )
    for name in [*weights, NO, SWAP]:
        pool = (
            test.version({NO: "zero", SWAP: "observed"}[name])
            if name in (NO, SWAP)
            else test
        )
        vec = weights.get(name, weights[PRIMARY])
        choices[label(name, seed)] = list(pool.key[greedy(pool, vec)])
    return choices, log, stats, store


def freeze(write=False, train=False):
    if train and os.environ.get("MKL_CBWR") != "COMPATIBLE":
        raise ValueError("Set MKL_CBWR=COMPATIBLE")
    z, parts, y, axis, data = setup()
    stages = generate("copd", z, data, y, axis, parts, False)
    test, q, pred = final_pool(z, y, axis, data)
    tally = {k: len(ix) for k, ix in parts.items()}
    print(tally, "cutoffs", stages["initial"].cutoff, test.cutoff)
    rows = []
    methods = {}
    for name in FULL:
        vec = pred[name]
        rows.append({"method": name, "cutoff": test.cutoff, "hash": tensor_digest(vec)})
        methods[name] = (
            q.sort_values([name, "key"], ascending=[False, True])
            .key.iloc[:10]
            .to_list()
        )
    cache = CACHE / "inflamed.npz"
    if write or not cache.is_file():
        np.savez_compressed(cache, **pred)
    with np.load(cache, allow_pickle=False) as archive:
        for k in FULL:
            np.testing.assert_array_equal(archive[k], pred[k])
    save(HERE / "predictions.csv", pd.DataFrame(rows), write)
    save(HERE / "rank.csv", q, write)
    w = []
    s = []
    r = []
    for seed in SEEDS:
        picks, log, stats, gen = policy(seed, stages, test, train, write)
        methods.update(picks)
        w.extend(log)
        s.extend(stats)
        r.extend(gen)
    failed = sum(
        numeric.omitted(k, seed) for k in (PRIMARY, STEADY, GAME) for seed in SEEDS
    )
    if len(methods) != 32 - failed or any(
        len(set(u)) != 10 or not set(u) <= set(test.key) for u in methods.values()
    ):
        raise ValueError("Bad choices")
    save(HERE / "draws.csv", pd.DataFrame(r), write)
    save(HERE / "weights.csv", pd.DataFrame(w), write)
    save(HERE / "diversity.csv", pd.DataFrame(s), write)
    save(
        HERE / "split.json",
        tally
        | {
            "development_threshold": stages["initial"].cutoff,
            "test_threshold": test.cutoff,
        },
        write,
    )
    title = {
        "title": "COPD · learn from the IL-13 response in primary human airway cells",
        "endpoint": f"A549 24 h RNA opposition at 10 µM above {test.cutoff:.6f} (full precision in predictions.csv).",
        "design": "Exploratory reuse of measured RNA. Omit all annotated HSP90 families during fitting. Ten choices from 260. No inference of mucus transport or patient benefit.",
        "source": "research/treatment/hsp90/PROTOCOL.md",
    }
    save(ROUND / "round.json", title, write)
    save(ROUND / "picks.json", methods, write)
    print("Primary", methods[PRIMARY])
    return methods


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    cli.add_argument("--train", action="store_true")
    args = cli.parse_args()
    freeze(args.write, args.train)

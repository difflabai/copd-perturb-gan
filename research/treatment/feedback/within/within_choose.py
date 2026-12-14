"""Select once using separate families. Archive every list before the held join."""

import argparse
import hashlib
import json
from dataclasses import replace

import numpy as np
import pandas as pd

# isort: off
from within_data import (
    CHOOSE,
    HALF,
    LEARN,
    TEST,
    TASKS,
    DIM,
    K,
    SEEDS,
    batch,
    check,
    directory,
    folder,
    rounds,
    metadata,
    read,
    save,
    score,
    examples,
)
from feedback_train import tensor_hash
from choose import (
    EARLY,
    LINK,
    BEST,
    ELITE,
    FRESH,
    NORMAL,
    RIDGE,
    CONTROL,
    PRIMARY_NAME,
    TITLE,
    END,
    tag,
)
from fitness import W, inputs, ridge
from propose import DRAW, gaussian
from v17 import VERSION, configuration

PRIMARY = "ParticleGAN within assay"
GAME = "Game settings within assay"
MODES = {"primary": PRIMARY, "game": GAME}
CROSS = {PRIMARY: PRIMARY_NAME, GAME: CONTROL}
SMALL = "Half initial families, "
FIXED = (EARLY, LINK, RIDGE, SMALL + RIDGE)
SAMPLED = (ELITE, BEST, FRESH, NORMAL, SMALL + ELITE)
SLOTS = [f"slot_{k}" for k in range(1, K + 1)]


def hash_file(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load_draws(d, seed, mode, elite):
    data = json.loads((folder(d) / f"{mode}-{seed}.json").read_text())
    expect = {
        "target": d,
        "mode": mode,
        "population": seed,
        "steps": 1200,
        "version": VERSION,
        "recipe": configuration()["recipe"],
        "examples_sha256": tensor_hash(elite),
        "trainer": 0 if mode == "game" else seed,
        "minibatch": 1 if mode == "game" else seed + 11,
        "sampler": 2 if mode == "game" else seed + 12,
    }
    if any(data[k] != v for k, v in expect.items()):
        raise ValueError("Wrong input or training settings")
    faults = data["failures"]
    if (
        (data["draws"] is None) != (len(faults) == 2)
        or len(faults) > 2
        or any("cholesky" not in err.lower() for err in faults)
    ):
        raise ValueError("Unrecorded failure")
    if data["draws"] is None:
        return None
    return check(data["draws"], DRAW)


def sensitivity(p, kind):
    return replace(p, x=inputs(p.x, p.x[:, 14], kind))


def choose(v, t, w):
    if (
        t.y is not None
        or v.y is None
        or v.study != t.study
        or set(t.keys) & set(v.keys)
    ):
        raise ValueError("Test labels, mixed assay or overlap")
    payments, order, ids = score(v, w)
    ix = order[0]
    all_picks = np.array([t.ids[t.order(x)] for x in w])
    return ix, all_picks, ids, payments


def information(d, files):
    root = folder(d)
    data = {n: hash_file(root / n) for n in files}
    data.update(
        {f"round/{n}": hash_file(rounds(d) / n) for n in ["round.json", "picks.json"]}
    )
    data["signals"] = hash_file(directory(d) / "extension/signals.csv.gz")
    data["prior"] = hash_file(directory(d) / "settings.csv")
    return data


def required():
    return [
        "development.csv",
        "membership.csv",
        "history.csv.gz",
        "settings.csv",
        "nominations.csv.gz",
        "search.csv",
    ] + [f"{m}-{s}.json" for m in ["examples", *MODES] for s in SEEDS]


def apply(d, write, controls=False):
    a, h, v, t = [batch(d, k) for k in (LEARN, HALF, CHOOSE, TEST)]
    fam = metadata(d)
    lab = fam[fam.split.eq(TEST)]
    previous = read(directory(d) / "settings.csv").set_index(
        "method", verify_integrity=True
    )
    picks = {}
    search = []
    log = []
    nominations = []
    policies = []

    def add(name, w, case=t, variant="full"):
        if name in picks or case.y is not None:
            raise ValueError("Duplicate method or unexpected outcome")
        picks[name] = case.ids[case.order(w)].tolist()
        policies.append(dict(method=name, mode=variant, **dict(zip(W, w, strict=True))))

    add(EARLY, np.eye(DIM)[14])
    check_early = (
        lab.sort_values(["initial_value", "inchi"], ascending=[False, True])
        .id[:5]
        .tolist()
    )
    if check_early != picks[EARLY]:
        raise ValueError("Changed measurement order")
    add(LINK, np.eye(DIM)[10])
    add(RIDGE, ridge([a]))
    add(SMALL + RIDGE, ridge([h]))
    for seed in SEEDS:
        elite, rng, start, top, pay, ids = examples(a, seed)
        np.testing.assert_array_equal(
            elite,
            np.array(json.loads((folder(d) / f"examples-{seed}.json").read_text())),
        )
        smaller = examples(h, seed)[0]
        for j, w in enumerate(start):
            log.append(
                record(seed, LEARN, "Initial", j, w, pay[j], j in top, a.ids[ids[j]])
            )
        candidates = {
            ELITE: elite.mean(0)[None, :],
            BEST: elite,
            FRESH: rng.uniform(-1, 1, size=(DRAW, DIM)),
            NORMAL: gaussian(elite, seed),
            SMALL + ELITE: smaller.mean(0)[None, :],
        }
        if not controls:
            for mode, key in MODES.items():
                candidates[key] = load_draws(d, seed, mode, elite)
                old = tag(CROSS[key], seed)
                if old in previous.index:
                    add("Other assays, " + old, previous.loc[old, W].to_numpy(float))
        for key, c in candidates.items():
            name = tag(key, seed)
            if c is None:
                search.append(
                    {"method": name, "draws": 0, "distinct": 0, "distinct_test": 0}
                )
                continue
            ix, picked, orders, payment = choose(v, t, c)
            add(name, c[ix])
            if picked[ix].tolist() != picks[name]:
                raise ValueError("Mismatch")
            search.append(
                {
                    "method": name,
                    "draws": len(c),
                    "distinct": len({tuple(sorted(row)) for row in orders}),
                    "distinct_test": len({tuple(sorted(row)) for row in picked}),
                    "index": ix,
                    "selection_net": payment[ix][0],
                    "selection_hits": payment[ix][1],
                    "selection_net_mean": np.mean([p[0] for p in payment]),
                }
            )
            for j, w in enumerate(c):
                log.append(
                    record(
                        seed, CHOOSE, name, j, w, payment[j], j == ix, v.ids[orders[j]]
                    )
                )
                nominations.append(
                    dict(
                        method=name,
                        index=j,
                        chosen=j == ix,
                        **dict(zip(SLOTS, picked[j], strict=True)),
                    )
                )
            if key in CROSS:
                for variant in ("no_state", "no_early"):
                    add(name + " / " + variant, c[ix], sensitivity(t, variant), variant)
    if any(len(set(z)) != K or not set(z) <= set(t.ids) for z in picks.values()):
        raise ValueError("Wrong panel")
    root = folder(d)
    print(d, len(picks), "methods", len(nominations), "nominal lists", flush=True)
    if controls:
        if write:
            raise ValueError("Incomplete design")
        return
    save(root / "search.csv", pd.DataFrame(search), write)
    save(root / "history.csv.gz", pd.DataFrame(log), write)
    save(root / "settings.csv", pd.DataFrame(policies), write)
    save(root / "nominations.csv.gz", pd.DataFrame(nominations), write)
    save(rounds(d) / "picks.json", picks, write)
    save(
        rounds(d) / "round.json",
        {
            "title": f"{TITLE[d]} · Learn from the same assay",
            "endpoint": END[d],
            "design": f"Historical outcomes known. Choose five from {len(t.ids)} held parents in {lab.group.nunique()} families. Fit on {len(a.ids)}, select on {len(v.ids)} from the same assay. Failed fits recorded separately.",
            "source": "research/treatment/feedback/within/PROTOCOL.md"
            if d == "copd"
            else "research/treatment/feedback/within/DESIGN.md",
        },
        write,
    )
    save(root / "lock.json", information(d, required()), write)


def record(seed, stage, name, j, w, amount, kept, ids):
    return dict(
        seed=seed,
        stage=stage,
        method=name,
        index=j,
        net=amount[0],
        hits=amount[1],
        running_total=amount[2],
        kept=kept,
        **dict(zip(SLOTS, ids, strict=True)),
        **dict(zip(W, w, strict=True)),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    p.add_argument("--controls", action="store_true")
    p.add_argument("--study", choices=TASKS)
    args = p.parse_args()
    for key in [args.study] if args.study else TASKS:
        apply(key, args.write, args.controls)

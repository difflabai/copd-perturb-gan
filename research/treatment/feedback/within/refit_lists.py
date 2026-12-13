"""Refit the simple comparison with progressively fewer neural forecasts."""

import argparse
import json
from dataclasses import replace

import numpy as np
import pandas as pd

# isort: off
from within_data import LEARN, HALF, TEST, TASKS, batch, folder, rounds, save
from within_choose import EARLY, RIDGE, SMALL, TITLE, END, hash_file
from input_checks import restrict
from fitness import ridge
from more_slots import extra_round, union
from within_results import locked

REDUCTIONS = {
    "full": "all forecasts",
    "no_state": "no generated profiles",
    "no_cellgemma": "no CellGemma",
    "no_neural_forecasts": "no neural forecasts",
}
SIZES = ("Ridge", "Smaller ridge", "Paired ridge")


def here(d):
    return rounds(d).parent / "2026-12-13-inputs"


def rank(training, target, key):
    if (
        training.y is None
        or target.y is not None
        or set(training.keys) & set(target.keys)
    ):
        raise ValueError("Expected disjoint training and test compounds")
    blank = np.zeros(16)
    tr, _ = restrict(replace(training, y=None), blank, key)
    q, _ = restrict(target, blank, key)
    w = ridge([replace(tr, y=training.y)])
    score = q.x @ w[:-1]
    if w[-1] != 0 or not np.isfinite(score).all():
        raise ValueError("Expected a static ridge")
    return q.ids[np.argsort(-score, kind="stable")[:10]].tolist(), w


def make(d, write):
    old, _ = locked(d)
    prior = json.loads((extra_round(d) / "picks.json").read_text())
    out = {EARLY: prior[EARLY]}
    a, h, q = (batch(d, stage) for stage in (LEARN, HALF, TEST))
    weights = []
    for key, label in REDUCTIONS.items():
        first, w = rank(a, q, key)
        second, v = rank(h, q, key)
        pair = union(first, second[:5])
        if key == "full" and (
            first != prior[RIDGE]
            or second[:5] != old[SMALL + RIDGE]
            or pair != prior["Ridge + " + SMALL + RIDGE]
        ):
            raise ValueError("Lost earlier control")
        for name, ids in zip(SIZES, [first, second, pair], strict=True):
            if len(set(ids)) != 10 or len(ids) != 10:
                raise ValueError("Duplicate or missing slots")
            out[name + " / " + label] = ids
        for name, params in zip(SIZES[:2], [w, v], strict=True):
            weights.append([name, label, *params])
    dst = here(d)
    save(dst / "picks.json", out, write)
    save(
        dst / "round.json",
        {
            "title": TITLE[d] + " · Does regression need the neural forecasts?",
            "endpoint": END[d],
            "design": "Historical diagnostic. Refit ridge on the same families after removing forecast groups. Ten slots, including a pair of rankings trained on full and smaller development sets.",
            "source": "research/treatment/feedback/within/INPUTS.md",
        },
        write,
    )
    root = folder(d)
    cols = ["method", "forecasts", *[f"w{i}" for i in range(1, 17)]]
    save(root / "refits.csv", pd.DataFrame(weights, columns=cols), write)
    lock = {
        s.name: hash_file(s)
        for s in (
            dst / "picks.json",
            dst / "round.json",
            root / "refits.csv",
            root / "INPUTS.md",
        )
    }
    save(root / "refits.json", lock, write)
    print(d, len(out), "ten-compound lists", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    for study in TASKS:
        make(study, args.write)

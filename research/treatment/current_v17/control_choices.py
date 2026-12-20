"""Freeze opposing gene directions and identities before opening treated bronchial wells."""

import argparse
import json

import numpy as np
import pandas as pd

import control_forward as f
from control_forward import P, c, save, stamp
from control_inputs import HB, OTHER, ROUND, SERIES, STATES

METHODS = ["Full", "Cached"]
LABELS = {
    "direct": "Direct lung",
    "reference": "Reference lung",
    "projected": "Compressed lung",
    "generated": "ParticleGAN lung",
    HB: "Bronchial controls",
    "A549": "A549 controls",
    OTHER: "Other bronchial series",
    **{
        HB + " " + k: "Bronchial plus " + n
        for k, n in zip(
            c.LUNG[1:], ["direct", "compression", "ParticleGAN"], strict=True
        )
    },
}


def unit(x, center=False):
    y = x - x.mean(-1, keepdims=True) if center else x
    d = np.linalg.norm(y, axis=-1, keepdims=True)
    if not np.isfinite(d).all() or (d <= 0).any():
        raise ValueError("No direction")
    return y / d


def extract(index, values, t, state):
    if (
        len(values) != len(index)
        or not index.index.equals(pd.RangeIndex(len(index)))
        or not t.id.is_unique
    ):
        raise ValueError("Misaligned drugs or outputs")
    pairs = index[index.state == state]
    blank = pairs[pairs.id == "blank"].set_index("target", verify_integrity=True)
    active = pairs[pairs.id != "blank"].set_index("id", verify_integrity=True)
    if set(active.index) != set(t.id):
        raise ValueError("Missing drug")
    expect = t.series.to_numpy() if state == OTHER else np.repeat("both", len(t))
    if set(expect) != set(blank.index) or not np.array_equal(
        active.loc[t.id, "target"], expect
    ):
        raise ValueError("Changed series")
    i = (
        pairs[pairs.id != "blank"]
        .reset_index()
        .set_index("id")["index"]
        .loc[t.id]
        .to_numpy()
    )
    j = (
        pairs[pairs.id == "blank"]
        .reset_index()
        .set_index("target")["index"]
        .loc[expect]
        .to_numpy()
    )
    x = values[i] - values[j]
    if not np.isfinite(x).all():
        raise ValueError("Invalid drug direction")
    return x


def line(state, method):
    return LABELS[state] + (" (cached)" if method == 1 else "")


def choices(t, g, idx, v):
    if (
        set(t.series) != set(SERIES)
        or v.shape != (len(idx), 2, len(g))
        or not t.id.is_unique
    ):
        raise ValueError("Different panel")
    direction = unit(-g.delta_direct.to_numpy())
    scores = t[["id", "series", "family", "name", "dose_uM"]].copy()
    picks = {}
    for state in STATES:
        changes = extract(idx, v, t, state)
        for i in range(2):
            label = line(state, i)
            scores[label] = unit(changes[:, i]) @ direction
            ordered = scores.sort_values([label, "id"], ascending=[False, True])
            picks[label] = ordered.id.iloc[:10].tolist()
    if len(picks) != 2 * len(STATES) or not all(
        len(set(ids)) == 10 for ids in picks.values()
    ):
        raise ValueError("Budget changed")
    return scores, picks


def manifest():
    paths = [
        P / "predictions.json",
        c.HERE / "control_choices.py",
        P / "scores.csv",
        ROUND / "round.json",
        ROUND / "picks.json",
    ]
    return {u.name: stamp(u) for u in paths}


def locked():
    t, g, idx, v = f.predictions()
    a, p = choices(t, g, idx, v)
    if json.loads((P / "choices.json").read_text()) != manifest():
        raise ValueError("Shortlist changed")
    save("scores.csv", a, True)
    save(ROUND / "picks.json", p, True)
    return t, g, idx, v, p


def run(check):
    t, g, idx, v = f.predictions()
    a, p = choices(t, g, idx, v)
    data = {
        "title": "COPD · what to tell CellGemma about untreated cells",
        "endpoint": "A favorable RNA direction on two bronchial repeats at one amount. No patient outcomes.",
        "design": "Ten picks from 72 combinations of drug, level and series. Same 6,934 genes and drug list in all methods. Full computation is primary.",
        "source": "research/treatment/current_v17/CONTROL_PLAN.md",
    }
    if len(t) != 72 or len(g) != 6934:
        raise ValueError("Axis changed")
    for k, s in [
        ("scores.csv", a),
        (ROUND / "round.json", data),
        (ROUND / "picks.json", p),
    ]:
        save(k, s, check)
    save("choices.json", manifest(), check)
    locked()
    print("frozen", len(p), "lists")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))

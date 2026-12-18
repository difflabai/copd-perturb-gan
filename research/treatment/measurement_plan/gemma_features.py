"""Combine exact other-line observations and cross-fitted CellGemma representations."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.linalg import solve

from common import HERE, PINS, load, publish, same, scope
from coverage_inputs import CELLS, GROUP, PANEL, UNRESOLVED
from coverage_scores import OUTCOME, PENDING, SOURCES, project_sources
from gemma_inputs import DEV, LEVEL, OUT, SINGLE, prompts, roster

SHA = "68ff017f1d7757a804ec36fb141632dce9045c7dcd05414a99a83e02dafa83a4"
IDS = ["comparison", *LEVEL]
NETWORK = {
    "prefix": "CellGemma drug",
    "direct": "CellGemma measured",
    "separate": "CellGemma generated",
}
DIRECT = ["Mean", "Median", "Best", "Worst", "First", "Rest", "Share positive"]
REFS = DIRECT + ["Generated " + k.lower() for k in DIRECT[:-1]]
COLS = REFS + list(NETWORK.values())


def references(d):
    root = scope(d)
    a = load(root / "paired_levels/all_lines.csv.gz")
    b = load(root / "paired_levels/cap_lines.csv.gz")
    c = load(root / "matched_cells/lines.csv.gz")
    x = load(HERE / "coverage" / d / "lines.csv")
    ref = load(OUT / d / "lines.csv")
    train = roster(d)
    old = train.loc[train.comparison.eq(DEV), "key"]
    jobs = [
        (DEV, a[a.key.isin(old)]),
        (OUTCOME, b),
        (PENDING, c[c.purpose.eq("blood")]),
        (OUTCOME, x[x.panel.eq(PANEL)]),
        (PENDING, x[x.panel.eq(UNRESOLVED)]),
        (SINGLE, ref),
    ]
    data = pd.concat(
        [
            v.loc[v.scope.eq("all"), [*GROUP, "plates", *SOURCES]].assign(
                comparison=tag
            )
            for tag, v in jobs
        ],
        ignore_index=True,
    )
    if (
        set(data.line) & {CELLS[d]}
        or (d == "alz" and "NEU" in set(data.line))
        or data.duplicated(["comparison", *GROUP]).any()
        or not data.plates.ge(2).all()
        or not np.isfinite(data[SOURCES]).all().all()
    ):
        raise ValueError("Invalid reference group")
    for _, r in data.groupby(["comparison", "key"]):
        if r.pert_dose.nunique() > 1 and not r.groupby("line").size().eq(2).all():
            raise ValueError("Unpaired reference")
    return data


def summarize(t):
    # Give a reference line one vote even if it has more plates than another.
    x = t.sort_values([*IDS, "line"])
    items = []
    for j, labels in [(0, DIRECT), (2, REFS[len(DIRECT) :])]:
        f, l = SOURCES[j : j + 2]
        g = x.assign(weaker=x[[f, l]].min(axis=1)).groupby(IDS)
        v = g.weaker.agg(["mean", "median", "max", "min"])
        v["first"] = g[f].mean()
        v["later"] = g[l].mean()
        if not j:
            v["share"] = (
                x.assign(positive=x[[f, l]].min(axis=1).gt(0))
                .groupby(IDS)
                .positive.mean()
            )
        v.columns = labels
        items.append(v)
    return pd.concat([g.size().rename("n"), *items], axis=1).reset_index()


def development(d, extra):
    base = scope(d)
    t = roster(d)
    y = load(
        base / "wider_plates/levels.csv.gz",
        usecols=LEVEL + ["held", "plates", "first", "later_direct"],
    )
    u = t[t.comparison.eq(DEV)][LEVEL].merge(
        y[y.held.eq(0)], on=LEVEL, how="left", validate="1:1"
    )
    if u.plates.lt(2).any() or u.isna().any().any():
        raise ValueError("Missing development outcome")
    u["label"] = u[["first", "later_direct"]].min(axis=1)
    data = t.merge(extra, on=[*IDS, "n"], validate="1:1", how="left")
    if len(t) != len(extra) or data.isna().any().any():
        raise ValueError("Loss of coverage")
    a = data.merge(u[LEVEL + ["label"]], on=LEVEL, how="left", validate="m:1")
    if (
        not a.label.notna().equals(a.fold.ge(0))
        or a.groupby("family").fold.apply(lambda s: s.clip(lower=-1).nunique()).max()
        != 1
    ):
        raise ValueError("Contamination")
    old = load(HERE / d / "response/features.csv")
    dev = old[old.panel.eq(DEV)].set_index("key")
    inside = a[a.fold.ge(0)]
    same(dev.label, inside.groupby("key").label.min().reindex(dev.index))
    # Each median must reproduce its old corresponding input.
    for level, field in [("low", "Lower response"), ("high", "Higher response")]:
        row = inside[inside.side.eq(level)].set_index("key")
        same(row.loc[dev.index, "Median"], dev[field])
    return a


def unpack(a):
    if a.dtype != np.uint16:
        raise ValueError("Precision changed")
    return (a.astype(np.uint32) << 16).view(np.float32).astype(float)


def directions(d, x):
    import hashlib

    f = OUT / d
    audit = json.loads((f / "inference.json").read_text())
    req = prompts(d)
    ids = x[LEVEL].merge(req[LEVEL + ["id"]], on=LEVEL, validate="m:1", how="left").id
    if ids.isna().any() or len(x) != len(ids):
        raise ValueError("Prompt count")
    distinct = set(ids)
    values = {}
    with np.load(f / "states.npz", allow_pickle=False) as pack:
        if (
            set(pack.files) != {"id", *NETWORK}
            or set(pack["id"]) != distinct
            or len(pack["id"]) != len(distinct)
        ):
            raise ValueError("Missing state")
        index = pd.Index(pack["id"]).get_indexer(ids)
        for k in NETWORK:
            z = pack[k]
            if hashlib.sha256(np.ascontiguousarray(z).tobytes()).hexdigest() != audit[
                "state_hashes"
            ][k] or z.shape != (len(distinct), 2560):
                raise ValueError("Embedding drift")
            values[k] = unpack(z)[index]
    return values


def fold_groups(fold):
    if set(fold[fold >= 0]) != set(range(5)):
        raise ValueError("Fold labels")
    for j in range(5):
        training = (fold >= 0) & (fold < max(3, j)) & (fold != j)
        yield np.flatnonzero(training), np.flatnonzero(fold == j)
    yield np.flatnonzero(fold >= 0), np.flatnonzero(fold < 0)


def predict(v, train, test, y):
    # As in repurpose/predictors.py, with training rows only for centering.
    mu = v[train].mean(axis=0)
    a = v - mu
    length = np.linalg.norm(a, axis=1, keepdims=True)
    if (
        not np.isfinite(a).all()
        or np.min(length) <= 0
        or not np.isfinite(y[train]).all()
    ):
        raise ValueError("Invalid kernel inputs")
    a = a / length
    k = a[train] @ a[train].T
    avg = y[train].mean()
    weights = solve(k + np.eye(len(train)), y[train] - avg, assume_a="pos")
    return avg + (a[test] @ a[train].T) @ weights


def stack(x, states):
    order = x.fold.to_numpy()
    y = x.label.to_numpy()
    out = np.full((len(x), len(NETWORK)), np.nan)
    for train, test in fold_groups(order):
        if (
            set(x.family.iloc[train]) & set(x.family.iloc[test])
            or np.isfinite(out[test]).any()
            or not np.isfinite(y[train]).all()
        ):
            raise ValueError("Overlapping families")
        for j, k in enumerate(NETWORK):
            out[test, j] = predict(states[k], train, test, y)
    if not np.isfinite(out).all():
        raise ValueError("Incomplete stack")
    return x.assign(**dict(zip(NETWORK.values(), out.T, strict=True)))


def compute(d, check):
    x = development(d, summarize(references(d)))
    publish(OUT / d / "reference.csv", x, check)
    return x


def run(d, check):
    a = compute(d, check)
    states = directions(d, a)
    t = stack(a, states)
    if t[COLS].isna().any().any() or len(COLS) != 16:
        raise ValueError("Incomplete predictors")
    publish(OUT / d / "features.csv", t, check)
    return t


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("disease", choices=PINS)
    cli.add_argument("--check", action="store_true")
    cli.add_argument("--cache", type=Path)
    args = cli.parse_args()
    if args.cache:
        project_sources(
            args.disease, args.cache, args.check, out=OUT, expected=SHA, paired=False
        )
        compute(args.disease, args.check)
    else:
        run(args.disease, args.check)

"""Nest the original predictors inside five outer family holdouts."""

import argparse
import hashlib
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

import gemma_features as gf
import gemma_rank as baseline
from common import HERE, PINS, fingerprint, load, publish, same, scope, source
from coverage_inputs import CELLS, GROUP
from coverage_scores import project_sources
from extend_inputs import prompts as extra_prompts
from extend_rank import OUT as EXTRA
from extend_rank import REF
from extend_retry import retry
from family_inputs import LEVEL, OUT, prompts
from gemma_inputs import DEV
from gemma_inputs import OUT as EARLIER
from gemma_rank import KEYS, METHODS

SHA = "3f9cd99455ad09fc2b2b1519c17e25858117aac581b5e1be089266d75625f9f0"
CURVE = [f"Direct {i}%" for i in (25, 50, 75)]
MODELS = [*METHODS, *CURVE]
DIMS = [*KEYS, "side", "pert_dose"]
IDENT = ["panel", "key", "family", "fold"]
SPLITS = range(5)


def full(d):
    a = load(OUT / "design.csv")
    return a[a.disease.eq(d)].reset_index(drop=True)


def embeddings(d, levels):
    # Use only the frozen network states. The earlier fitted predictors all
    # depended on some or all of the current test families.
    ids = pd.MultiIndex.from_frame(levels[LEVEL])
    if not ids.is_unique:
        raise ValueError("Duplicate prompt")
    x = load(EARLIER / d / "roster.csv")
    h = x[x.comparison.eq(DEV)][LEVEL]
    old = load(EXTRA / "design.csv")
    other = old[old.disease.eq(d)][LEVEL]
    missing = levels[levels.old_lines.isna()][LEVEL]
    both = [h, other, missing]
    index = pd.MultiIndex.from_frame(pd.concat(both, ignore_index=True))
    if not index.is_unique or len(index) != len(ids) or not ids.isin(index).all():
        raise ValueError("Lost a prompt")
    # directions verifies the checksum, 2560 coordinates and IDs including
    # the listed part of the original state archive.
    base = gf.directions(d, x)
    arrays = []
    for f, func, t in ((EXTRA, extra_prompts, other), (OUT, prompts, missing)):
        with patch.multiple(gf, OUT=f, prompts=func):
            arrays.append(gf.directions(d, t))
    ix = index.get_indexer(ids)
    return {
        k: np.vstack(
            [base[k][x.comparison.eq(DEV).to_numpy()], *[v[k] for v in arrays]]
        )[ix]
        for k in gf.NETWORK
    }


def metadata(d, design):
    lines = load(OUT / d / "lines.csv")
    if (
        lines.duplicated(GROUP).any()
        or lines.line.eq(CELLS[d]).any()
        or d == "alz"
        and lines.line.eq("NEU").any()
        or lines.plates.lt(2).any()
        or not np.isfinite(lines[gf.SOURCES]).all().all()
    ):
        raise ValueError("Contaminated sources")
    obs = load(OUT / d / "members.csv")
    if (
        obs.duplicated(["panel", "family"]).any()
        or obs.groupby("family").fold.nunique().max() != 1
    ):
        raise ValueError("Repeated test relative")
    m = pd.concat(
        [
            obs.rename(columns={"panel": "comparison", side: "pert_dose"}).assign(
                side=side
            )
            for side in ("low", "high")
        ],
        ignore_index=True,
    )
    wanted = m[["comparison", *LEVEL, "cells"]].copy()
    wanted["line"] = wanted.cells.str.split("|", regex=False)
    wanted = wanted.explode("line")
    ref = wanted.merge(lines, on=GROUP, how="left", validate="m:1")
    if len(ref) != 3 * len(m) or ref.plates.isna().any():
        raise ValueError("Incomplete triple")
    query = gf.summarize(ref)
    trial = m[["comparison", "key", "family", "fold", "pert_dose", "side"]].merge(
        query, on=gf.IDS, validate="1:1"
    )
    trial = trial.merge(
        design[[*LEVEL, "fold", "name", "family"]],
        on=[*LEVEL, "fold", "family"],
        validate="m:1",
    )
    if len(trial) != len(m) or not trial.n.eq(3).all():
        raise ValueError("Incorrect panel")
    basic = gf.summarize(lines.assign(comparison=DEV))
    a = design.merge(basic, on=LEVEL + ["n"], validate="1:1").assign(side="all")
    if not a[LEVEL].equals(design[LEVEL]) or not a.fold.ge(0).all():
        raise ValueError("Unaligned measurements")
    return a, trial.sort_values(["comparison", *LEVEL], ignore_index=True)


def split(d, outer, families):
    unique = set(families)

    def number(k):
        return hashlib.sha256(f"{d}|{outer}|{k}".encode()).digest()

    return sorted(unique, key=lambda k: (number(k), k))


def stages(d, outer, a, trial):
    ins = a[a.fold.ne(outer)].copy()
    test = trial[trial.fold.eq(outer)].copy()
    order = split(d, outer, ins.family)
    excluded = set(a[a.fold.eq(outer)].family)
    if (
        set(order) & excluded
        or set(order) & set(test.family)
        or set(ins.key) & set(test.key)
        or not set(test.family) <= excluded
        or len(order) < 5
        or not len(test)
    ):
        raise ValueError("Split family")
    folds = {k: i % 5 for i, k in enumerate(order)}
    # Only read training labels into the example table.
    measurements = load(
        scope(d) / "wider_plates/levels.csv.gz",
        usecols=[*LEVEL, "held", "plates", "first", "later_direct"],
    )
    dev = measurements[measurements.held.eq(0) & measurements.key.isin(ins.key)].copy()
    dev["label"] = dev[["first", "later_direct"]].min(axis=1, skipna=False)
    z = ins.merge(
        dev[[*LEVEL, "plates", "label"]], on=LEVEL + ["plates"], validate="1:1"
    )
    if len(z) != len(ins) or not np.isfinite(z.label).all():
        raise ValueError("Missing training result")
    z["fold"] = z.family.map(folds)
    test["label"] = np.nan
    test["fold"] = -1
    return pd.concat([z[REF], test[REF]], ignore_index=True), order


def curve(x, pred, order):
    import fit

    y = x.label.to_numpy()
    raw = x[gf.COLS].to_numpy()
    mask = x.fold.lt(0)
    if not x.loc[mask, DIMS].reset_index(drop=True).equals(pred[DIMS]):
        raise ValueError("Query order changed")
    weights = []
    for name, pct in zip([*CURVE, "Direct ridge"], [25, 50, 75, 100], strict=True):
        n = (len(order) * pct + 99) // 100
        use = x.family.isin(order[:n])
        if (use & mask).any() or x.loc[use, "family"].nunique() != n:
            raise ValueError("Learning curve leak")
        b, offset = fit.regression(raw, y, list(range(len(gf.DIRECT))), use.to_numpy())
        scores = raw[mask] @ b + offset
        if name in CURVE:
            pred[name] = scores
        else:
            same(pred[name], scores)
        weights.append(
            dict(
                method=name,
                percent=pct,
                families=n,
                drugs=x.loc[use, "key"].nunique(),
                rows=use.sum(),
                intercept=offset,
                **dict(zip(gf.COLS, b, strict=True)),
            )
        )
    return pd.DataFrame(weights)


def paired(pred, outer):
    levels = pred.pivot(index=KEYS, columns="side", values="pert_dose")[["low", "high"]]
    if (
        len(levels) * 2 != len(pred)
        or not levels.low.gt(0).all()
        or not levels.high.ge(levels.low * 2).all()
        or not np.isfinite(pred[MODELS]).all().all()
    ):
        raise ValueError("Wrong pair")
    both = levels.join(pred.groupby(KEYS)[MODELS].min()).reset_index()
    return both.rename(columns={"comparison": "panel"}).assign(fold=outer)


def fit_one(d, outer, a, trial, states, replay, check):
    x, order = stages(d, outer, a, trial)
    ix = pd.MultiIndex.from_frame(a[LEVEL]).get_indexer(
        pd.MultiIndex.from_frame(x[LEVEL])
    )
    if ix.min() < 0:
        raise ValueError("Missing frozen context")
    data = gf.stack(x, {k: v[ix] for k, v in states.items()})
    if (
        not x.fold.ge(0).equals(data.label.notna())
        or not np.isfinite(data[gf.COLS]).all().all()
    ):
        raise ValueError("Invalid folds")
    tag = f"fold_{outer}"
    f = OUT / d
    path = f / tag
    publish(path / "features.csv", data, check)
    with patch.object(baseline, "OUT", f), retry(d, path, replay):
        pred = baseline.proposal(tag, data, check, replay)
    learning = curve(data, pred, order)
    publish(path / "curve.csv", learning, check)
    publish(path / "predictions.csv", pred, check)
    y = paired(pred, outer)
    print(d, outer, len(order), len(data) - len(pred), len(y), flush=True)
    return y


def lock(d):
    f = OUT / d
    files = [
        HERE / "FAMILY_PLAN.md",
        OUT / "design.csv",
        OUT / "reference_samples.csv",
        EXTRA / d / "lock.json",
        EARLIER / d / "lock.json",
        *[
            f / n
            for n in [
                "members.csv",
                "questions.csv",
                "lines.csv",
                "plates.csv",
                "inputs.csv",
                "inference.json",
                "prompts.csv",
                "states.npz",
                "predictions.csv",
            ]
        ],
    ]
    for i in SPLITS:
        p = f / f"fold_{i}"
        files.extend(
            p / n
            for n in [
                "features.csv",
                "transforms.csv",
                "training_22.json",
                "training_251.json",
                "proposals_22.csv.gz",
                "proposals_251.csv.gz",
                "search.csv",
                "weights.csv",
                "ridge.csv",
                "predictions.csv",
                "curve.csv",
            ]
        )
    return {str(p.relative_to(HERE)): fingerprint(p) for p in files}


def run(d, outer, replay, check):
    source(d)
    levels = full(d)
    a, trial = metadata(d, levels)
    states = embeddings(d, levels)
    if outer is not None:
        fit_one(d, outer, a, trial, states, replay, check)
        return
    results = [fit_one(d, j, a, trial, states, replay, check) for j in SPLITS]
    table = pd.concat(results, ignore_index=True).sort_values(IDENT, ignore_index=True)
    expected = load(OUT / d / "members.csv")
    fields = IDENT + ["low", "high"]
    if (
        len(table) != len(expected)
        or len(table.merge(expected, on=fields, validate="1:1")) != len(table)
        or table.duplicated(["panel", "family"]).any()
    ):
        raise ValueError("Invalid cross validation")
    publish(OUT / d / "predictions.csv", table, check)
    publish(OUT / d / "lock.json", lock(d), check)
    print("verified" if check else "locked", d, len(table))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("disease", choices=PINS)
    p.add_argument("--check", action="store_true")
    p.add_argument("--replay", action="store_true")
    p.add_argument("--cache", type=Path)
    p.add_argument("--fold", type=int, choices=SPLITS)
    args = p.parse_args()
    if args.cache:
        project_sources(
            args.disease, args.cache, args.check, out=OUT, expected=SHA, paired=False
        )
    else:
        run(args.disease, args.fold, args.replay, args.check)

"""Rebuild comparison inputs, excluding reserved target outcomes throughout."""

import argparse
import gzip
import hashlib
from unittest.mock import patch

import numpy as np
import pandas as pd

import extend_rank as er
import family_fit as ff
import gemma_features as gf
import gemma_rank as gr
import head_rank as hr
import proposal_fit as pf
from common import HERE, PINS, load, publish, same, scope
from gemma_inputs import LEVEL

OUT = HERE / "matching"
PCTS = (25, 50, 75, 100)
FIELDS = ["key", "pert_dose", "family", "fold", "inchikey", "n", "plates"]
TARGET = ["first", "later_direct", "label"]
REP = list(gf.NETWORK.values())
COVER = ["amounts", "three", "all"]
PLAN = "67b879b0f029a2cb11052549324abb1e8449786e"


def compressed(path, table, check):
    raw = table.to_csv(index=False, lineterminator="\n", float_format="%.17g").encode()
    if check:
        if gzip.decompress(path.read_bytes()) != raw:
            raise ValueError(f"Stale {path}")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(gzip.compress(raw, compresslevel=6, mtime=0))


def earlier(d):
    old = pf.features(pf.folder(d, "full"))
    used = old[old.fold.ge(0)].reset_index(drop=True)
    ref = gf.references(d)
    prior = ref[ref.comparison.eq(gf.DEV)]
    lines = pd.concat([prior, load(er.OUT / d / "lines.csv")], ignore_index=True)
    # The earlier panel sometimes required common lines across amounts.
    tab = gf.summarize(lines.assign(comparison=gf.DEV))
    q = used[LEVEL].merge(tab, on=LEVEL, how="left", validate="1:1")
    if len(tab) != len(used) or not q.n.eq(used.n).all():
        raise ValueError("Earlier lines")
    same(q[gf.REFS], used[gf.REFS])
    return used, lines


def compare_panels(d):
    old, lines = earlier(d)
    whole = load(ff.OUT / d / "lines.csv")
    overlap = lines.merge(whole, on=gf.GROUP, validate="1:1")
    if len(lines) != len(overlap):
        raise ValueError("Dropped a reference line")
    for k in [*gf.SOURCES, "plates"]:
        same(overlap[k + "_x"], overlap[k + "_y"])
    base = ff.full(d)
    data, _ = ff.metadata(d, base)
    keeper = pd.MultiIndex.from_frame(old[LEVEL])
    ids = pd.MultiIndex.from_frame(data[LEVEL])
    if not keeper.is_unique or not ids.is_unique or not keeper.isin(ids).all():
        raise ValueError("Changed training amounts")
    order = np.r_[ids.get_indexer(keeper), np.flatnonzero(~ids.isin(keeper))]
    design = base.iloc[order].reset_index(drop=True)
    data = data.iloc[order].reset_index(drop=True)
    y = load(
        scope(d) / "wider_plates/levels.csv.gz",
        usecols=[*LEVEL, "held", "plates", *TARGET[:2]],
    )
    # Discard all held rows before the first join.
    dev = y.loc[y.held.eq(0)].drop(columns="held")
    x = data[[*FIELDS, *gf.REFS]].merge(
        dev, on=[*LEVEL, "plates"], how="left", validate="1:1"
    )
    x["label"] = x[TARGET[:2]].min(axis=1, skipna=False)
    early = x.iloc[: len(old)]
    keys = [*LEVEL, "family", "fold"]
    if (
        not early[keys].equals(old[keys])
        or not x[LEVEL].equals(design[LEVEL])
        or x.isna().any().any()
        or x.plates.lt(2).any()
        or x.fold.lt(0).any()
        or x.groupby("family").fold.nunique().max() != 1
        or x.groupby("key").family.nunique().max() != 1
        or early.n.lt(old.n).any()
    ):
        raise ValueError("Invalid development set")
    same(early.label, old.label)
    fixed = early.n.eq(old.n)
    same(early.loc[fixed, gf.REFS], old.loc[fixed, gf.REFS])
    x["prior_n"] = old.n.reindex(x.index, fill_value=0)
    return x, design, old, lines, whole


def held_states(d, query):
    # Verify each archived prompt and digest. An amount can recur on older lists.
    old = load(er.PRIOR / d / "reference.csv")
    before = gf.directions(d, old)
    new = hr.roster(d)
    with patch.multiple(gf, OUT=hr.OUT, prompts=hr.prompts):
        extra = gf.directions(d, new)
    keep = old.fold.lt(0)
    if old.loc[keep, "label"].notna().any() or not new.fold.lt(0).all():
        raise ValueError("Unexpected reserved outcome")
    asked = pd.concat([old.loc[keep, LEVEL], new[LEVEL]], ignore_index=True)
    index = pd.MultiIndex.from_frame(asked)
    target = pd.MultiIndex.from_frame(query[LEVEL])
    uniq = index.unique()
    place = np.flatnonzero(~index.duplicated())
    if not target.is_unique or not target.isin(uniq).all():
        raise ValueError("Missing reserved state")
    states = {}
    for k in gf.NETWORK:
        v = np.vstack([before[k][keep.to_numpy()], extra[k]])
        if not np.array_equal(v, v[place[uniq.get_indexer(index)]]):
            raise ValueError("Repeated prompt changed")
        states[k] = v[place[uniq.get_indexer(target)]]
    return states


def disjoint(train, test):
    if (
        test.fold.ge(0).any()
        or train.fold.lt(0).any()
        or train.label.isna().any()
        or "label" in test
        and test.label.notna().any()
        or any(set(train[k]) & set(test[k]) for k in ("key", "family", "inchikey"))
    ):
        raise ValueError("Reserved family in fit or outcome in prediction")


def common_support(design, panel, lines):
    keys = {dose: set(x.key) for dose, x in panel.groupby("pert_dose")}
    families = dict(zip(panel.key, panel.family, strict=True))
    available = {k: frozenset(x.line) for k, x in lines.groupby(LEVEL)}
    lookup = {}
    for lo, hi, names in (
        design[["low", "high", "lines"]].drop_duplicates().itertuples(index=False)
    ):
        required = set(names.split("|"))
        n = [set() for _ in COVER]
        for drug in keys.get(lo, set()) & keys.get(hi, set()):
            both = available[drug, lo] & available[drug, hi]
            for i, ok in enumerate((True, len(both & required) >= 3, required <= both)):
                if ok:
                    n[i].add(families[drug])
        lookup[lo, hi, names] = [len(s) for s in n]
    return np.array([lookup[t.low, t.high, t.lines] for t in design.itertuples()])


def coverage(pairs, old, prior, dev, lines):
    blocks = {}
    last = None
    for tag, data, available in [
        ("old", old, prior),
        ("lines", old, lines),
        ("full", dev, lines),
    ]:
        n = common_support(pairs, data, available)
        if (np.diff(n, axis=1) > 0).any() or last is not None and np.any(n < last):
            raise ValueError("Inconsistent matches")
        blocks.update(dict(zip([f"{tag}_{s}" for s in COVER], n.T, strict=True)))
        last = n
    return pairs.assign(**blocks)


def nested(d, dev):
    entry = pd.Series(index=dev.index, dtype="int64")
    for _, x in dev.groupby("fold"):
        order = sorted(
            set(x.family),
            key=lambda k: hashlib.sha256(f"{d}|curve|{k}".encode()).digest(),
        )
        for p in PCTS[::-1]:
            entry.loc[
                x.index[x.family.isin(order[: int(np.ceil(len(order) * p / 100))])]
            ] = p
    if entry.isna().any() or entry.groupby(dev.family).nunique().max() != 1:
        raise ValueError("Partial family")
    return entry.astype(int)


def regress(train, levels):
    raw = train[gf.COLS].to_numpy()
    y = train.label.to_numpy()
    if train.fold.lt(0).any() or not np.isfinite(y).all() or not np.isfinite(raw).all():
        raise ValueError("Development only")
    z, mu, sd = pf.scaled(raw, np.ones(len(train), bool))
    scores = {}
    fitted = []
    for model, n in zip(
        gr.BASE[2:], [len(gf.DIRECT), len(gf.REFS), len(gf.COLS)], strict=True
    ):
        v = z[:, :n]
        coef = np.zeros(len(gf.COLS))
        coef[:n] = np.linalg.solve(v.T @ v + np.eye(n), v.T @ (y - y.mean()))
        b = coef / sd
        bias = y.mean() - mu @ b
        fitted.append(
            {"model": model, "intercept": bias, **dict(zip(gf.COLS, b, strict=True))}
        )
        scores[model] = levels[gf.COLS].to_numpy() @ b + bias
    return scores, pd.DataFrame(fitted)


def predict_pairs(design, levels, methods):
    rows = hr.inputs(design)
    with patch.object(hr, "METHODS", methods):
        return hr.difference(design, hr.collapse(rows, levels))


def run(d, check=False):
    dest = OUT / d
    dev, design, old, prior, lines = compare_panels(d)
    asks = load(hr.OUT / "design.csv")
    query = asks.loc[asks.disease.eq(d), FIELDS].reset_index(drop=True)
    disjoint(dev, query)
    comparisons = load(hr.OUT / d / "design.csv")
    support = coverage(comparisons, old, prior, dev, lines)
    compressed(dest / "coverage.csv.gz", support, check)
    a = ff.embeddings(d, design)
    b = held_states(d, query)
    joined = pd.concat([dev, query], ignore_index=True)
    states = {k: np.vstack([a[k], b[k]]) for k in a}
    dev["entry"] = nested(d, dev)
    historical = load(hr.OUT / d / "levels.csv")
    fits = []
    totals = []
    curves = {}
    for pct in PCTS:
        used = np.r_[dev.entry.le(pct), np.ones(len(query), bool)]
        stacked = gf.stack(
            joined.loc[used].reset_index(drop=True),
            {k: v[used] for k, v in states.items()},
        )
        train = stacked[stacked.fold.ge(0)].reset_index(drop=True)
        test = stacked[stacked.fold.lt(0)].reset_index(drop=True)
        disjoint(train, test)
        levels = hr.summarize(d, hr.inputs(comparisons), test)
        # The archive also includes drugs with no eligible opponent.
        historical = levels[hr.INDEX].merge(
            historical, on=hr.INDEX, how="left", validate="1:1"
        )
        for k in [*hr.INDEX, "n"]:
            if not levels[k].equals(historical[k]):
                raise ValueError("Changed common lines")
        same(levels[gf.REFS], historical[gf.REFS])
        predictions, fit = regress(train, levels)
        fits.append(fit.assign(percent=pct))
        totals.append(
            {
                "percent": pct,
                "rows": len(train),
                "families": train.family.nunique(),
                "drugs": train.key.nunique(),
            }
        )
        for model, score in predictions.items():
            curves[model if pct == 100 else f"{model} {pct}"] = score
        if pct != 100:
            continue
        train["entry"] = dev.entry
        compressed(dest / "training.csv.gz", train, check)
        # Isolate extra lines with exactly the original CellGemma readouts.
        control = train.iloc[: len(old)].copy()
        control[REP] = old[REP]
        compressed(dest / "restored.csv.gz", control[[*LEVEL, *REP]], check)
        primary = historical[[*hr.INDEX, *REP]]
        compressed(dest / "prior.csv.gz", primary, check)
        prior_scores, _ = regress(
            control, primary.assign(**{k: levels[k] for k in gf.REFS})
        )
        curves.update({s + " restored": t for s, t in prior_scores.items()})
        curves[gr.GEM] = levels[REP].mean(axis=1)
        compressed(dest / "levels.csv.gz", levels, check)
        base = predict_pairs(
            comparisons, levels.assign(**curves), [*gr.BASE[:2], *curves]
        )
        compressed(dest / "baseline.csv.gz", base, check)
    publish(dest / "ridge.csv", pd.concat(fits, ignore_index=True), check)
    publish(dest / "learning.csv", pd.DataFrame(totals), check)
    print(
        d,
        "rows",
        len(old),
        len(dev),
        "more lines",
        int(dev.prior_n.gt(0).mul(dev.prior_n.lt(dev.n)).sum()),
        "comparison support",
    )
    print(
        support.loc[
            support.rule.eq("highest"), [c for c in support if c.endswith("three")]
        ].agg(["median", lambda t: t.ge(30).sum()])
    )


def inputs(d, restored=False):
    used = load(OUT / d / "training.csv.gz")
    test = load(OUT / d / "levels.csv.gz")
    if restored:
        k = load(OUT / d / "restored.csv.gz")
        u = load(OUT / d / "prior.csv.gz")
        used = used[used.prior_n.gt(0)].copy()
        if not used[LEVEL].equals(k[LEVEL]) or not test[hr.INDEX].equals(u[hr.INDEX]):
            raise ValueError("Earlier order")
        used[REP] = k[REP]
        test[REP] = u[REP]
    if (
        used.fold.lt(0).any()
        or not used.label.notna().all()
        or not np.isfinite(used[gf.COLS]).all().all()
    ):
        raise ValueError("Unsafe development rows")
    return used, test


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("disease", choices=PINS)
    p.add_argument("--check", action="store_true")
    opt = p.parse_args()
    run(opt.disease, opt.check)

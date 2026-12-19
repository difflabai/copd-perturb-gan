"""Build two-drug decisions from development families, with identical doses and lines."""

import argparse
from itertools import combinations
from unittest.mock import patch

import numpy as np
import pandas as pd

import family_fit as ff
import gemma_features as gf
import head_rank as hr
import proposal_fit as pf
from common import PINS, load, publish
from matching_inputs import LEVEL, OUT, compressed, inputs

STAGES = {"examples": (0, 1, 2), "keep": (3,), "choose": (4,)}
DOSES = ["low", "high"]
EDGES = ["a", "b", *DOSES, "lines"]
IDS = ["a_low", "a_high", "b_low", "b_high"]
FAMILIES = ["family_a", "family_b"]


def metadata(dev, lines, design, folds):
    x = dev.loc[dev.fold.isin(folds)].copy()
    if x.duplicated(LEVEL).any() or x.groupby("key").family.nunique().max() != 1:
        raise ValueError("Ambiguous drug")
    if not set(folds) <= set(range(5)) or not set(x.fold) == set(folds):
        raise ValueError("Missing stage")
    names = dict(zip(x.key, x.family, strict=True))
    settings = {s: set(t.key) for s, t in x.groupby("pert_dose")}
    available = {
        k: frozenset(t.line) for k, t in lines[lines.key.isin(x.key)].groupby(LEVEL)
    }
    edges = []
    for lo, hi in design.index:
        drugs = sorted(settings.get(lo, set()) & settings.get(hi, set()))
        panels = {k: available[k, lo] & available[k, hi] for k in drugs}
        for a, b in combinations(drugs, 2):
            if names[a] == names[b]:
                continue
            same = panels[a] & panels[b]
            if len(same) >= 3:
                edges.append((a, b, lo, hi, "|".join(sorted(same)), names[a], names[b]))
    pairs = pd.DataFrame(edges, columns=[*EDGES, *FAMILIES])
    if pairs.empty:
        raise ValueError("No matched training decisions")
    for drug in ("a", "b"):
        raw = x.set_index(LEVEL)
        for target, k in [("first", "initial"), ("later_direct", "later")]:
            values = [
                raw[target]
                .reindex(pd.MultiIndex.from_frame(pairs[[drug, side]]))
                .to_numpy()
                for side in DOSES
            ]
            pairs[f"{k}_{drug}"] = np.minimum(*values)
        pairs[f"minimum_{drug}"] = pairs[
            [f"{k}_{drug}" for k in ("initial", "later")]
        ].min(axis=1)
    for k in ("initial", "later", "minimum"):
        pairs[k] = np.sign(pairs[f"{k}_a"] - pairs[f"{k}_b"])
    if pairs.isna().any().any():
        raise ValueError("Unavailable development outcome")
    return pairs


def weight(data, design):
    p = data.loc[data.minimum.ne(0)].reset_index(drop=True)
    if p.empty or p.family_a.eq(p.family_b).any() or p.duplicated(EDGES).any():
        raise ValueError("Invalid or empty set of decisions")
    # Family order is arbitrary. Two drugs may share a family with another pair.
    names = np.sort(p[FAMILIES].to_numpy(), axis=1)
    tag = p[DOSES].assign(left=names[:, 0], right=names[:, 1])
    freq = tag.groupby(list(tag)).left.transform("size")
    groups = tag.drop_duplicates().groupby(DOSES).size()
    wanted = design.reindex(groups.index)
    if wanted.isna().any() or (wanted <= 0).any():
        raise ValueError("Unregistered doses")
    by_family = wanted / wanted.sum() / groups
    w = (
        by_family.reindex(pd.MultiIndex.from_frame(p[DOSES])).to_numpy()
        / freq.to_numpy()
    )
    if (w <= 0).any() or abs(w.sum() - 1) > 1e-12:
        raise ValueError("Bad training weight")
    return p.assign(weight=w), int(wanted.sum()), len(wanted)


def features(d, pairs, train):
    rows = hr.inputs(pairs)
    with patch.object(hr, "OUT", ff.OUT):
        levels = hr.summarize(d, rows, train)
    lookup = pd.MultiIndex.from_frame(levels[hr.INDEX])
    ix = {}
    for k in ("a", "b"):
        for side in DOSES:
            index = pd.MultiIndex.from_frame(pairs[[k, side, "lines"]])
            found = lookup.get_indexer(index)
            if (found < 0).any():
                raise ValueError("Missing matched reference")
            ix[f"{k}_{side}"] = found
    return pairs.assign(**ix), levels


def batch(pairs, levels, dev, fold):
    if not set(pairs.family_a) | set(pairs.family_b) <= set(
        dev.family[dev.fold.isin(STAGES[fold])]
    ):
        raise ValueError("Unrelated family")
    earlier = 4 if fold == "choose" else 3
    ix = dev.fold.lt(earlier) & dev.fold.ge(0)
    _, mu, sd = pf.scaled(dev[gf.COLS].to_numpy(), ix.to_numpy())
    z = (levels[gf.COLS].to_numpy() - mu) / sd
    pick = pairs[IDS].to_numpy()
    if (pick < 0).any() or (pick >= len(z)).any() or not np.isfinite(z).all():
        raise ValueError("Feature mapping")
    for k in ("a", "b"):
        for s in DOSES:
            q = levels.iloc[pairs[f"{k}_{s}"].to_numpy()][hr.INDEX].reset_index(
                drop=True
            )
            if not q.equals(pairs[[k, s, "lines"]].set_axis(hr.INDEX, axis=1)):
                raise ValueError("Mismatched levels")
    return (
        z[pick.T],
        pairs.minimum.to_numpy(),
        pairs.weight.to_numpy(),
        pairs[FAMILIES].to_numpy(),
    )


def panels(d, dev):
    for stage in STAGES:
        a = load(OUT / d / f"{stage}_edges.csv.gz")
        b = load(OUT / d / f"{stage}_levels.csv.gz")
        yield stage, batch(a, b, dev, stage)


def primary(d):
    design = load(hr.OUT / d / "design.csv")
    return design[design.rule.eq("highest")].groupby(DOSES).size()


def run(d, check=False):
    dev, _ = inputs(d)
    design = primary(d)
    all_lines = load(ff.OUT / d / "lines.csv")
    stats = []
    details = []
    for stage, folds in STAGES.items():
        raw = metadata(dev, all_lines, design, folds)
        p, supported, n = weight(raw, design)
        pairs, levels = features(d, p, dev[dev.fold.isin(folds)])
        repeats = p.initial.ne(0) & p.later.ne(0)
        agrees = p.initial.eq(p.later)
        if not repeats.any():
            raise ValueError("No repeat")
        batch(pairs, levels, dev, stage)
        stats.append(
            {
                "stage": stage,
                "eligible": len(raw),
                "pairs": len(pairs),
                "drugs": len(set(p.a) | set(p.b)),
                "families": len(set(p.family_a) | set(p.family_b)),
                "opponents": len(p[["a", "b"]].drop_duplicates()),
                "dose_pairs": n,
                "total_dose_pairs": len(design),
                "represented": supported,
                "requested": int(design.sum()),
                "missing_weight": 1 - supported / design.sum(),
                "repeats": repeats.sum(),
                "agree": (repeats & agrees).sum(),
                "weighted_agreement": np.average(
                    agrees[repeats], weights=p.weight[repeats]
                ),
            }
        )
        audit = p.groupby(DOSES).agg(
            comparisons=("weight", "size"), weight=("weight", "sum")
        )
        detail = design.rename("requested").to_frame().join(audit).fillna(0)
        details.append(detail.assign(stage=stage).reset_index())
        compressed(OUT / d / f"{stage}_edges.csv.gz", pairs, check)
        compressed(OUT / d / f"{stage}_levels.csv.gz", levels, check)
        print(
            d,
            stage,
            len(pairs),
            "pairs",
            len(levels),
            "unique summaries",
            supported,
            "of",
            design.sum(),
        )
    publish(OUT / d / "stages.csv", pd.DataFrame(stats), check)
    publish(OUT / d / "amounts.csv", pd.concat(details, ignore_index=True), check)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("disease", choices=PINS)
    p.add_argument("--check", action="store_true")
    opt = p.parse_args()
    run(opt.disease, opt.check)

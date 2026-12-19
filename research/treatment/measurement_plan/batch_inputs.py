"""Recompute the three CellGemma readouts and all input scaling in each permitted panel."""

import argparse
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

import batch_control as bc
import batch_metadata as bm
import expanded_freeze as ef
import expanded_training as et
import family_fit as ff
import gemma_features as gf
import gemma_rank as gr
import head_rank as hr
import matching_inputs as mi
import matching_pairs as mp
from common import PINS, load, publish, same
from gemma_inputs import LEVEL

ALL = "full"
GROUPS = (ALL, *map(str, range(bm.SIZE)))
BASE = [*gr.BASE, gr.GEM]


def source(d):
    et.frozen(d)
    pairs, mask = bm.run(d, True)
    old, added, more, original, new = ef.inputs(d)
    dev = load(et.OUT / d / "training.csv.gz")
    panel, held, design = bm.rosters(d)
    if (
        not mask[mi.FIELDS].equals(panel)
        or not dev[mi.FIELDS].equals(panel)
        or not design.equals(pairs[list(design)])
        or len(dev) != len(old) + len(added)
    ):
        raise ValueError("Changed input order")
    mi.disjoint(dev, held)
    parts = mi.held_states(d, held)
    states = {k: np.vstack([original[k], new[k], parts[k]]) for k in gf.NETWORK}
    lines = pd.concat([load(ff.OUT / d / "lines.csv"), more], ignore_index=True)
    if (
        lines.duplicated(gf.GROUP).any()
        or not np.isfinite(dev[["label", *gf.COLS]]).all().all()
    ):
        raise ValueError("Incomplete development set")
    return design, pairs, mask, dev, held, lines, states


def panel(d, data, group):
    if group not in GROUPS:
        raise ValueError("Unknown group")
    design, pairs, mask, dev, held, lines, states = data
    if group == ALL:
        keep = np.ones(len(dev), bool)
        ids = np.arange(len(pairs))
    else:
        keep = mask[group].to_numpy()
        ids = np.flatnonzero(pairs.block.eq(int(group)))
    if not len(ids) or not keep.any():
        raise ValueError("No training or test data")
    q = design.iloc[ids].reset_index(drop=True)
    kept = dev.loc[keep].reset_index(drop=True)
    rows = hr.inputs(q)
    levels = pd.concat(
        [rows[["key", k]].rename(columns={k: "pert_dose"}) for k in mp.DOSES],
        ignore_index=True,
    ).drop_duplicates()
    use = pd.MultiIndex.from_frame(held[LEVEL]).isin(pd.MultiIndex.from_frame(levels))
    asked = held.loc[use].reset_index(drop=True)
    if len(asked) != len(levels):
        raise ValueError("Missing prompt")
    mi.disjoint(kept, asked)
    joined = pd.concat([kept.drop(columns=mi.REP), asked], ignore_index=True)
    active = np.r_[keep, use]
    stacked = gf.stack(joined, {k: v[active] for k, v in states.items()})
    x = stacked.iloc[: len(kept)].reset_index(drop=True)
    test = stacked.iloc[len(kept) :].reset_index(drop=True)
    mi.disjoint(x, test)
    if group == ALL:
        same(x[mi.REP], dev[mi.REP])
    t = lines.merge(kept[LEVEL], on=LEVEL, validate="m:1")
    if len(t) != x.n.sum() or t.duplicated(gf.GROUP).any():
        raise ValueError("Wrong reference set")
    return ids, q, x, t, hr.summarize(d, rows, test)


def training(d, x, lines, folder, check):
    design = mp.primary(d)
    info = []
    for stage, folds in mp.STAGES.items():
        try:
            raw = mp.metadata(x, lines, design, folds)
        except ValueError as e:
            if str(e) != "No matched training decisions":
                raise
            raw = None
        if raw is None or not raw.minimum.ne(0).any():
            info.append(
                {
                    "stage": stage,
                    "comparisons": 0,
                    "families": 0,
                    "covered": 0,
                    "requested": int(design.sum()),
                }
            )
            continue
        p, support, _ = mp.weight(raw, design)
        pairs, levels = mp.features(d, p, x[x.fold.isin(folds)])
        mp.batch(pairs, levels, x, stage)
        mi.compressed(folder / f"{stage}_edges.csv.gz", pairs, check)
        mi.compressed(folder / f"{stage}_levels.csv.gz", levels, check)
        info.append(
            {
                "stage": stage,
                "comparisons": len(pairs),
                "families": len(set(pairs.family_a) | set(pairs.family_b)),
                "covered": support,
                "requested": int(design.sum()),
            }
        )
    return pd.DataFrame(info)


def run(d, cache, check):
    data = source(d)
    summaries = []
    for group in GROUPS:
        dest = cache / group / d
        ids, q, x, t, levels = panel(d, data, group)
        mi.compressed(dest / "training.csv.gz", x, check)
        mi.compressed(dest / "levels.csv.gz", levels, check)
        publish(dest / "design.csv", q.assign(position=ids), check)
        scores, fit = mi.regress(x, levels)
        scores[gr.GEM] = levels[mi.REP].mean(axis=1)
        publish(dest / "ridge.csv", fit, check)
        predicted = mi.predict_pairs(q, levels.assign(**scores), BASE)
        mi.compressed(dest / "baseline.csv.gz", predicted, check)
        if group == ALL:
            earlier = load(et.OUT / d / "baseline.csv.gz")
            base = earlier[earlier.rule.eq(bm.PRIMARY)].reset_index(drop=True)
            if not q.equals(base[list(q)]):
                raise ValueError("Question changed")
            same(predicted[BASE], base[BASE])
        publish(dest / "lines.csv", t, check)
        with patch.object(ff, "OUT", dest.parent):
            stages = training(d, x, t, dest, check)
        summaries.append(stages.assign(group=group, rows=len(x), test=len(q)))
        print(
            d,
            group,
            len(x),
            "amounts",
            len(q),
            "held",
            stages.comparisons.tolist(),
            flush=True,
        )
    publish(bc.OUT / d / "stages.csv", pd.concat(summaries, ignore_index=True), check)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("disease", choices=PINS)
    p.add_argument("cache", type=Path)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    run(args.disease, args.cache, args.check)

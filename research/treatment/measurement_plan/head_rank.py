"""Score each pair on the exact common reference lines with the frozen models."""

import argparse
import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

import extend_rank as er
import gemma_features as gf
import gemma_rank as gr
from common import HERE, PINS, SEEDS, fingerprint, load, publish, same
from coverage_inputs import CELLS, GROUP
from coverage_scores import OUTCOME, SOURCES, project_sources
from gemma_inputs import LEVEL
from gemma_rank import METHODS
from head_inputs import OUT, prompts, roster

SHA = "46e05e95902d33b95573ed57e2ee9b8e6a754ee6c7e1c0ce18c3ae0b18b1ca6a"
INDEX = [*LEVEL, "lines"]
BOTH = ["key", "low", "high", "lines"]
REP = list(gf.NETWORK.values())


def stacked(d):
    if er.hashes(d) != json.loads((er.OUT / d / "lock.json").read_text()):
        raise ValueError("Original scores changed")
    x, original = er.pool(d)
    p = er.OUT / d / er.ALL
    old = load(p / "features.csv")
    if not x.equals(old[er.REF]):
        raise ValueError("Original inputs changed")
    new = roster(d)
    with patch.multiple(gf, OUT=OUT, prompts=prompts):
        extra = gf.directions(d, new)
    train, before = list(gf.fold_groups(x.fold.to_numpy()))[-1]
    if (
        not new.fold.lt(0).all()
        or set(x.family.iloc[train]) & set(new.family)
        or x.label.iloc[before].notna().any()
        or set(x.key.iloc[train]) & set(new.key)
    ):
        raise ValueError("Test contamination")
    y = np.r_[x.label.to_numpy(), np.full(len(new), np.nan)]
    test = np.r_[before, np.arange(len(x), len(y))]
    levels = pd.concat([x.iloc[before][LEVEL], new[LEVEL]], ignore_index=True)
    for field, name in gf.NETWORK.items():
        # Use exactly the original training rows, centering and regularization.
        v = np.vstack([original[field], extra[field]])
        score = gf.predict(v, train, test, y)
        same(score[: len(before)], old[name].iloc[before])
        levels[name] = score
    # Repeated old queries may use the same drug and amount in several lists.
    if (
        levels.groupby(LEVEL)[REP].agg(lambda v: v.max() - v.min()).to_numpy().max()
        > 1e-12
    ):
        raise ValueError("Conflicting repeated embedding predictions")
    levels = levels.drop_duplicates(LEVEL)
    design = load(OUT / "design.csv")
    z = design[design.disease.eq(d)]
    v = z.merge(levels, on=LEVEL, validate="1:1")
    if (
        len(v) != len(z)
        or not v.fold.lt(0).all()
        or not np.isfinite(v[REP]).all().all()
    ):
        raise ValueError("Missing embeddings")
    prior = old.iloc[before].reset_index(drop=True)
    check = load(p / "predictions.csv")
    if not prior[[*gr.KEYS, "side", "pert_dose"]].equals(
        check[[*gr.KEYS, "side", "pert_dose"]]
    ):
        raise ValueError("Held query mismatch")
    same(apply(d, prior)[METHODS], check[METHODS])
    return v, check[check.comparison.eq(OUTCOME)]


def apply(d, x):
    p = er.OUT / d / er.ALL
    standard = load(p / "transforms.csv").set_index("feature").loc[gf.COLS]
    raw = x[gf.COLS].to_numpy()
    z = (raw - standard["mean"].to_numpy()) / standard.scale.to_numpy()
    weights = load(p / "weights.csv").set_index("model")
    scores = {
        m: z @ weights.loc[m, gf.COLS].to_numpy(dtype=float)
        for m in [*SEEDS, *gr.ABLATE, *gr.CONTROLS]
    }
    linear = load(p / "ridge.csv").set_index("model")
    for m in gr.BASE[2:]:
        scores[m] = (
            raw @ linear.loc[m, gf.COLS].to_numpy(dtype=float)
            + linear.at[m, "intercept"]
        )
    scores[gr.GEM] = x[REP].mean(axis=1)
    a = x.assign(**scores)
    if not np.isfinite(a[METHODS]).all().all():
        raise ValueError("Missing score")
    return a


def inputs(targets):
    endpoints = pd.concat(
        [
            targets[[k, "low", "high", "lines"]].rename(columns={k: "key"})
            for k in ("a", "b")
        ],
        ignore_index=True,
    )
    return endpoints.drop_duplicates(BOTH).sort_values(BOTH, ignore_index=True)


def summarize(d, rows, emb):
    job = pd.concat(
        [
            rows[["key", s, "lines"]].rename(columns={s: "pert_dose"})
            for s in ("low", "high")
        ],
        ignore_index=True,
    ).drop_duplicates(INDEX)
    job = job.sort_values(INDEX, ignore_index=True)
    job["comparison"] = np.arange(len(job))
    q = job.assign(line=job.lines.str.split("|", regex=False)).explode("line")
    lines = load(OUT / d / "lines.csv")
    t = q.merge(lines, on=GROUP, validate="m:1")
    if (
        len(t) != len(q)
        or t.duplicated(["comparison", "line"]).any()
        or t.plates.lt(2).any()
        or set(t.line) & ({CELLS[d], "NEU"} if d == "alz" else {CELLS[d]})
        or not np.isfinite(t[SOURCES]).all().all()
    ):
        raise ValueError("Reference coverage")
    r = gf.summarize(t)
    a = r.merge(job, on=gf.IDS, validate="1:1").merge(
        emb[[*LEVEL, *REP]], on=LEVEL, validate="m:1"
    )
    if (
        len(a) != len(job)
        or a.n.lt(3).any()
        or not a.n.eq(a.lines.str.count(r"\|") + 1).all()
    ):
        raise ValueError("Missing job")
    return a.sort_values(INDEX, ignore_index=True)


def collapse(rows, levels):
    # Keep the scores of both drugs as separate rows. Only the direction will
    # be used, because scores from different methods have different scales.
    blocks = []
    for side in ["low", "high"]:
        a = rows[[*BOTH]].copy()
        a["pert_dose"] = a[side]
        x = a.merge(levels[[*INDEX, *METHODS]], on=INDEX, validate="m:1", how="left")
        if not np.isfinite(x[METHODS]).all().all() or not x[BOTH].equals(rows[BOTH]):
            raise ValueError("Missing endpoint")
        blocks.append(x[METHODS].to_numpy())
    return pd.concat(
        [rows[BOTH], pd.DataFrame(np.minimum(*blocks), columns=METHODS)], axis=1
    )


def difference(design, pred):
    t = []
    for side in ("a", "b"):
        x = design[[side, "low", "high", "lines"]].rename(columns={side: "key"})
        v = x.merge(pred, on=BOTH, how="left", validate="m:1")
        if not x.equals(v[BOTH]) or not np.isfinite(v[METHODS]).all().all():
            raise ValueError("Incomplete comparison")
        t.append(v[METHODS].to_numpy())
    return pd.concat([design, pd.DataFrame(t[0] - t[1], columns=METHODS)], axis=1)


def lock(d):
    f = OUT / d
    files = [
        HERE / "HEAD_TO_HEAD_PLAN.md",
        er.OUT / d / "lock.json",
        OUT / "design.csv",
        OUT / "reference_samples.csv",
    ]
    files.extend(
        f / k
        for k in [
            "all_pairs.csv",
            "design.csv",
            "inputs.csv",
            "lines.csv",
            "plates.csv",
            "states.npz",
            "prompts.csv",
            "inference.json",
            "levels.csv",
            "drug_scores.csv",
            "predictions.csv",
        ]
    )
    return {str(p.relative_to(HERE)): fingerprint(p) for p in files}


def run(d, check):
    f = OUT / d
    design = load(f / "design.csv")
    emb, prev = stacked(d)
    rows = inputs(design)
    full = load(f / "all_pairs.csv")
    earlier = full[full.previous]
    jobs = pd.concat([rows, earlier[BOTH]], ignore_index=True).drop_duplicates(BOTH)
    levels = apply(d, summarize(d, jobs, emb))
    # Rebuild the complete earlier eligible cases and all methods, including
    # those for which no other drug happened to be comparable.
    for side in ("low", "high"):
        v = earlier[["key", "lines", side, "n"]].rename(columns={side: "pert_dose"})
        v = v.merge(levels[[*INDEX, "n", *METHODS]], on=[*INDEX, "n"], validate="1:1")
        k = prev[prev.side.eq(side) & prev.n.ge(3)]
        if len(v) != len(earlier) or len(v) != len(k):
            raise ValueError("Original amount coverage")
        same(
            v.set_index(LEVEL)[METHODS].sort_index(),
            k.set_index(LEVEL)[METHODS].sort_index(),
        )
    scores = collapse(rows, levels)
    preds = difference(design, scores)
    publish(f / "levels.csv", levels, check)
    publish(f / "drug_scores.csv", scores, check)
    publish(f / "predictions.csv", preds, check)
    publish(f / "lock.json", lock(d), check)
    print(d, len(prev), len(earlier), len(levels), len(scores), len(preds))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("d", choices=PINS)
    p.add_argument("--cache", type=Path)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    if a.cache is not None:
        project_sources(a.d, a.cache, a.check, out=OUT, expected=SHA, paired=False)
    else:
        run(a.d, a.check)

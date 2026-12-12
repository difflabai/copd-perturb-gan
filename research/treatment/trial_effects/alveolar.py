"""Replay the COPD alveolar models and freeze the target panel before comparisons."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from registry import HERE, save

sys.path.insert(0, str(HERE.parent / "current_v17"))

from independent import retrieve
from inputs import basis, expression, spaces
from reconstruct import class_means, coefficient, empirical
from v17 import SEEDS, STEPS, VERSION, configuration, replay

from trial_rank import LABELS, order

MODEL = HERE.parent / "current_v17"
ROUND = HERE.parents[1] / "rounds/2026-12-12-alveolar-placebo"
KEYS = ["separate", "conditional", "direct", "empirical"]
RULES = {
    place + "_" + k: title + " · " + LABELS[k]
    for place, title in (("at2", "AT2"), ("basal", "Basal"))
    for k in KEYS
}


def centers(space, seed):
    with np.load(MODEL / "fit" / f"{space.name}-{seed}.npz") as state:
        if (
            state["training_sha256"].item() != space.signature()
            or state["seed"].item() != seed
        ):
            raise ValueError("Wrong joint fold or seed")
        replay(state)
        joint = state[f"support_{STEPS[-1]}"].astype(float).mean(axis=1)
    separate = retrieve(MODEL, space, seed)[STEPS[-1]].mean(axis=1)
    return {"conditional": joint, "separate": separate}


def detect(x, donor):
    return {
        "cells": (x > 0).sum(axis=0),
        "donors": pd.DataFrame(x > 0, index=donor)
        .groupby(level=0)
        .any()
        .sum()
        .to_numpy(),
    }


def gene_matrix(folder, links):
    x, names, cells = expression(folder)
    genes = pd.Index(
        sorted(set(links.loc[links.unique_symbol, "gene"]) & set(names)), name="gene"
    )
    return (
        x[:, names.get_indexer(genes)].toarray().astype(float),
        genes,
        cells.donor_id.to_numpy(str),
    )


def predict(space, rows, x, donor, genes):
    np.testing.assert_array_equal(donor, space.donor)
    train = np.isin(donor, space.train)
    ids, cnt = np.unique(donor[rows], return_counts=True)
    if (
        not np.array_equal(ids, space.train)
        or not np.all(cnt == 64)
        or not train[rows].all()
    ):
        raise ValueError("Projection rows")
    beta = coefficient(space.coord[rows], x[rows])

    def delta(u):
        return empirical(class_means(u, space.labels[train], donor[train]))

    pred = {
        "direct": delta(x[train]),
        "empirical": delta(space.coord[train].astype(float) @ beta),
    }
    fits = [centers(space, seed) for seed in SEEDS]
    for key in ["conditional", "separate"]:
        means = np.mean([c[key] for c in fits], axis=0)
        pred[key] = (means[1] - means[0]) @ beta
    counts = detect(x[train], donor[train])
    frame = pd.DataFrame({"fold": space.name, "gene": genes, **counts, **pred})
    if (
        not frame.loc[frame.cells == 0, KEYS].eq(0).all().all()
        or not np.isfinite(frame[KEYS].to_numpy()).all()
    ):
        raise ValueError("Unexpected target value")
    return frame


def rank(links, raw, basal):
    signed = raw.groupby("gene")[KEYS].mean()
    mapped = links.gene.where(links.unique_symbol)
    t = links[["parent", "gene"]].copy()
    t["covered"] = mapped.isin(signed.index)
    t["detected"] = mapped.isin(raw.loc[raw.cells.gt(0), "gene"])
    for k in KEYS:
        t["at2_" + k] = mapped.map(signed[k].abs()).fillna(0)
    agg = t.drop(columns="gene").groupby("parent").max()
    scores = basal[["trial", "parent", "name", "genes", "covered", *KEYS]].rename(
        columns={k: "basal_" + k for k in ["covered", *KEYS]}
    )
    if (
        set(scores.parent) != set(t.parent)
        or not scores.parent.is_unique
        or len(scores) != 21
    ):
        raise ValueError("Trial set changed")
    return scores.merge(agg, left_on="parent", right_index=True, validate="one_to_one")


def freeze(scores, write):
    if not np.isfinite(scores[list(RULES)]).all().all():
        raise ValueError("Missing scores")
    choices = {v: order(scores, k, 5) for k, v in RULES.items()}
    save(HERE / "alveolar_scores.csv", scores, write)
    save(ROUND / "picks.json", choices, write)
    spec = json.loads((ROUND.parent / "2026-12-12-placebo/round.json").read_text())
    spec.update(
        title="COPD · overlapping tissue comparison on the same placebo panel",
        source="research/treatment/trial_effects/ALVEOLAR.md",
    )
    save(ROUND / "round.json", spec, write)
    for label, p in choices.items():
        print(label, scores.set_index("parent").loc[p, "name"].tolist())


def run(folder, write):
    torch.set_num_threads(1)
    if VERSION != "0.18.0" or configuration()["recipe"] != "unified_v17":
        raise ValueError("Wrong release")
    links = pd.read_csv(HERE / "genes.csv", keep_default_na=False)
    basal = pd.read_csv(HERE / "targets.csv", float_precision="round_trip")
    x, genes, donor = gene_matrix(folder, links)
    parts = []
    for i, s in enumerate(spaces(folder)):
        with basis(i) as b:
            parts.append(predict(s, b["selected_rows"], x, donor, genes))
    if len(parts) != 3:
        raise ValueError("Wrong fold count")
    raw = pd.concat(parts, ignore_index=True)
    save(HERE / "alveolar_genes.csv", raw, write)
    freeze(rank(links, raw, basal), write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    run(a.folder, a.write)

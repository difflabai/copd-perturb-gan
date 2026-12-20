"""Rank the nonbronchial observations without reading bronchial expression."""

import argparse
import json
from pathlib import Path

import pandas as pd

import bronchial_data as b
from bronchial_data import HERE, OUT, ROOT, ROUND, a, d

BUDGET = 10


def method(source, model):
    return f"{source} {model}"


PRIMARY = method(b.ALL, b.PG)
REFERENCES = [
    method(src, m)
    for src, m in [
        (b.ALL, b.RAW),
        (b.ALL, b.MAP),
        (b.SINGLE, b.RAW),
        (b.ALL, b.QUANTITY),
    ]
]


def sources(ids, x, genes, path):
    t, mat = b.matrix(path, x)
    if t.cell_id.eq(b.TARGET).any():
        raise ValueError("Unexpected target in source")
    ref, spaces = b.axes(d.read(), genes)
    if ref.shape != (9302, 16):
        raise ValueError("Check panel")
    layouts = {k: b.average_layout(t, ids, k) for k in b.SOURCES}
    frames = []
    vectors = {}
    for mode in b.ALTS:
        v = b.detect(t, b.profile(mat, t, mode), genes, ref)
        for key, (info, w) in layouts.items():
            u, z = b.scores(info, w, v, ref, b.depth(t))
            u["source"] = key
            u["processing"] = mode
            frames.append(u)
            if mode == b.MAIN:
                vectors[key] = z
    return pd.concat(frames, ignore_index=True), vectors, spaces, ref


def ranking(ids, scores):
    tables = []
    picks = {}
    q = scores[scores.processing.eq(b.MAIN)]
    for src in b.SOURCES:
        each = q[q.source.eq(src)]
        counts = each.groupby("id").replicate.agg(["size", "nunique"])
        if not counts.eq(2).all().all():
            raise ValueError("Check replicate labels")
        total = ids.loc[ids[b.SINGLE], b.LABELS] if src == b.SINGLE else ids[b.LABELS]
        worst = each.groupby("id").min(numeric_only=True)
        r = total.merge(worst, on="id", how="left", validate="1:1")
        if r.isna().any().any():
            raise ValueError("Lost a drug")
        for label in [*d.METHODS, *(f"{m}_half" for m in b.CORE), b.QUANTITY]:
            rule = method(src, label)
            board = r[[*b.LABELS, label]].rename(columns={label: "score"})
            board = board.sort_values(
                ["score", *b.KEY], ascending=[False, True, True, True]
            )
            board["rule"] = rule
            board["order_with_extra"] = range(1, len(board) + 1)
            shared = board.id.isin(ids.loc[ids[b.SINGLE], "id"])
            board["rank"] = shared.cumsum().where(shared)
            picks[rule] = board.id[shared].tolist()[:BUDGET]
            if len(set(picks[rule])) < BUDGET:
                raise ValueError("Budget")
            tables.append(board)
    return pd.concat(tables, ignore_index=True), picks


def manifest():
    files = [
        HERE / k
        for k in (
            "BRONCHIAL_PLAN.md",
            "bronchial_data.py",
            "bronchial_predict.py",
            "airway/directions.json",
        )
    ]
    files.extend(
        OUT / k
        for k in (
            "levels.csv",
            "layout.csv",
            "sources.csv.gz",
            "order.csv.gz",
            "genes.csv",
        )
    )
    files.extend([ROUND / "picks.json", ROUND / "round.json"])
    return {
        "archive": b.PIN,
        "files": {str(k.relative_to(ROOT.parent)): a.cd.stamp(k) for k in files},
    }


def frozen():
    if json.loads((OUT / "lock.json").read_text()) != manifest():
        raise ValueError("Test changed")


def prepare(path, check):
    ids, x, genes = b.archive(path)
    t, _, _, ref = sources(ids, x, genes, path)
    order, choices = ranking(ids, t)
    design = {
        "title": "COPD · can other cells pick a bronchial response?",
        "endpoint": "Two positive RNA scores in bronchial cells at one amount. No function or safety test.",
        "design": "Historical test. Ten of 80 drug, amount and series combinations, each measured twice.",
        "source": "research/treatment/current_v17/BRONCHIAL_PLAN.md",
    }
    for k, v in [
        (OUT / "levels.csv", ids),
        (OUT / "layout.csv", x),
        (OUT / "sources.csv.gz", t),
        (OUT / "order.csv.gz", order),
        (OUT / "genes.csv", pd.DataFrame({"gene": ref.index})),
        (ROUND / "picks.json", choices),
        (ROUND / "round.json", design),
    ]:
        b.publish(k, v, check)
    b.publish("lock.json", manifest(), check)
    frozen()
    print(
        len(choices),
        "lists of",
        BUDGET,
        "from",
        ids[b.SINGLE].sum(),
        "shared conditions",
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    prepare(args.archive, args.check)

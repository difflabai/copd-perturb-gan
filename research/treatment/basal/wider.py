"""Preserve the full-gene comparisons separately from the original eight-drug test."""

import argparse
import itertools
from pathlib import Path

import numpy as np
import pandas as pd

from benchmark import HERE, NAMES, export, unit
from cohort import split

BASE = HERE.parent / "current_v17"
METHODS = ("conditional", "separate", "direct", "empirical")


def prepare():
    x = pd.read_csv(BASE / "recon_vectors.csv.gz", index_col="gene")
    assert x.shape == (23623, 16) and x.index.is_unique and np.isfinite(x).all().all()
    return {
        p: x[[p + "-" + name for name in METHODS]].set_axis(METHODS, axis=1)
        for p, _, _ in split()
    }


def forecasts(z, frame):
    rows = []
    for p, _, _ in split():
        f = frame[[p + "_" + n for n in NAMES]]
        ix = z[p].index.intersection(frame.index)
        x = unit(f.loc[ix].values.T)
        for m in METHODS:
            h = unit(-z[p].loc[ix, m].values)
            for name, cos in zip(NAMES, x @ h, strict=True):
                rows.append(
                    {
                        "profile": p,
                        "drug": name,
                        "method": m,
                        "genes": len(ix),
                        "cosine": cos,
                    }
                )
    stats = pd.DataFrame(rows)
    table = (
        stats.groupby(["drug", "method"], sort=False)
        .cosine.agg(["mean", "min", "max"])
        .reset_index()
    )
    table["rank"] = table.groupby("method")["mean"].rank(ascending=False)
    return stats, table.sort_values(["method", "rank", "drug"])


def matched(z, delta):
    from evaluate import compare

    scores = {k: np.full((2, 8), np.nan) for k in METHODS}
    for p, _, test in split():
        use = z[p].index.intersection(delta.index)
        assert len(use) == len(z[p])
        y = delta.loc[use].iloc[:, test].values.T
        for method in METHODS:
            h = unit(-z[p].loc[use, method].values)
            scores[method][:, test] = np.stack([y @ h, unit(y) @ h])
    signs = np.asarray(list(itertools.product((-1, 1), repeat=8)))
    pooled = []
    pairs = []
    for k, (p, c) in scores.items():
        assert np.isfinite(c).all()
        null = signs @ p / 8
        pooled.append(
            {
                "method": k,
                "genes": len(use),
                "positive": (p > 0).sum(),
                "projection": p.mean(),
                "cosine": c.mean(),
                "sign_p": (abs(null) >= abs(p.mean()) - 1e-12).mean(),
            }
        )
        for base in ("direct", "empirical"):
            if k == base:
                continue
            for i, measure in enumerate(["projection", "cosine"]):
                pairs.append(
                    {
                        "method": k,
                        "baseline": base,
                        "measure": measure,
                        **compare(scores[k][i], scores[base][i]),
                    }
                )
    return pd.DataFrame(pooled), pd.DataFrame(pairs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--long", action="store_true")
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--outcomes", type=Path)
    args = parser.parse_args()
    z = prepare()
    # Reading the treatment comparison requires verified predictions for both budgets.
    for prefix in (
        ["", "extended/"] if args.outcomes else ["extended/" if args.long else ""]
    ):
        f = pd.read_csv(HERE / (prefix + "predicted.csv.gz"), index_col="gene")
        row, rank = forecasts(z, f)
        write = args.write and args.outcomes is None
        export(prefix + "wider_scores.csv", row, write)
        export(prefix + "wider_priorities.csv", rank, write)
        print(rank[rank.drug.eq("quercetin")].to_string(index=False))
    if args.outcomes:
        from evaluate import experiment, versions

        versions()
        _, _, v, q, _, _ = experiment(args.outcomes)
        pooled, pairs = matched(z, q - v)
        export("wider_observed.csv", pooled, args.write)
        export("wider_differences.csv", pairs, args.write)
        print(pooled.to_string(index=False))

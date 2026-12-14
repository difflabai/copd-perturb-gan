"""Evaluate the frozen lung-cell comparison and show effects of individual omissions."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from chemistry import HERE, output
from lung import RANKS, cellular, choose


def order(score, y):
    i, j = np.triu_indices(len(y), 1)
    signs = np.sign((score[i] - score[j]) * (y[i] - y[j]))
    return 0.5 + 0.5 * signs.mean()


def scores(table):
    results = []
    for assay, sub in table.groupby("assay"):
        if len(sub) < 5:
            continue
        best = sub.sort_values(["log_cell", "key"]).head(5)
        passing = sub.log_cell.le(np.log10(300) + 1e-10).sum()
        y = -sub.log_cell.to_numpy()
        for method in RANKS + ["constant"]:
            val = sub[method].to_numpy() if method != "constant" else np.zeros(len(y))
            coef = spearmanr(val, y).statistic if np.ptp(val) > 0 else np.nan
            if method == "constant":
                hits = 5 * passing / len(sub)
                overlap = 25 / len(sub)
            else:
                picks = sub.sort_values([method, "key"], ascending=[False, True]).iloc[
                    :5
                ]
                hits = picks.log_cell.le(np.log10(300) + 1e-10).sum()
                overlap = len(set(picks.key) & set(best.key))
            omits = [order(np.delete(val, i), np.delete(y, i)) for i in range(len(y))]
            results.append(
                {
                    "cell": sub.cell.iloc[0],
                    "assay": assay,
                    "n": len(sub),
                    "active": passing,
                    "method": method,
                    "rho": coef,
                    "order": order(val, y),
                    "min_omit": min(omits),
                    "max_omit": max(omits),
                    "top5_overlap": overlap,
                    "hits": hits,
                }
            )
    return pd.DataFrame(results)


def main(folder, write):
    obs, sig = cellular(folder, True)
    assert pd.read_csv(HERE / "cell_coverage.csv").matrix_sha256.eq(sig).all()
    actual = obs.groupby(["assay", "key"]).log_cell.median()
    table = pd.read_csv(HERE / "cell_scores.csv")
    output(choose(table), "cell_picks", False)
    table = table.join(actual, on=["assay", "key"])
    assert np.isfinite(table.log_cell).all()
    outcomes = table[["cell", "assay", "key", "molecule"]].assign(
        enzyme_nm=10**-table.measured,
        cell_nm=10**table.log_cell,
        cell_to_enzyme=10 ** (table.log_cell + table.measured),
    )
    output(outcomes, "cell_outcomes", write)
    base = scores(table)
    output(base, "cell_test", write)
    partial = pd.read_csv(HERE / "cell_curve_scores.csv").join(
        actual, on=["assay", "key"]
    )
    rows = []
    for (pct, n, rep), sub in partial.groupby(["pct", "n", "rep"]):
        assert sub.log_cell.notna().all()
        rows.append(scores(sub).assign(training=n, percentage=pct, seed=rep))
    curve = pd.concat(rows, ignore_index=True)
    output(
        curve.groupby(["cell", "assay", "method", "training", "percentage"])[
            ["rho", "order", "top5_overlap", "hits"]
        ]
        .mean()
        .reset_index(),
        "cell_learning",
        write,
    )
    print(
        base[["cell", "n", "active", "method", "rho", "order", "hits"]]
        .round(3)
        .to_string(index=False)
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    main(a.folder, a.write)

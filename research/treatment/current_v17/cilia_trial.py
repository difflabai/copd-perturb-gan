"""Apply the fixed cell transition to treated cohorts, retaining the separate panels."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import airway_trial as az
import cilia_eval as ev
import cilia_fit as c
import treated_score as ts
from cilia_fit import a
from cilia_fit import validation as val


def cases(folder, disarm, trial):
    for q, alloc, _ in az.cases(trial, disarm / "hgnc_complete_set.txt"):
        yield q, alloc
    for q in ts.randomized(disarm):
        if q.scale == "original":
            yield q, None
    for q in ts.treatment(folder):
        if q.main:
            yield q, None


def estimate(x, w, axes):
    q = x - x.mean(1, keepdims=True)
    d = axes - axes.mean(0)
    norms = np.linalg.norm(d, axis=0)
    if norms.min() <= 1.0e-12:
        raise ValueError("Insufficient signal")
    z = q @ (d / norms)
    g = q @ q.T

    def align(draw):
        n = np.sqrt(((draw @ g) * draw).sum(-1))
        if n.min() <= 1.0e-12:
            raise ValueError("Empty sample")
        return (draw @ z) / np.expand_dims(n, -1)

    return w @ z, align(w), align, z


def compare(study, alloc, ref, panel, genes):
    base = ref.loc[genes]
    variables = base.loc[:, base.std() > 1.0e-12]
    if list(variables) != list(ref):
        raise ValueError("Invalid comparison")
    x = study.data[genes].to_numpy(float)
    w, drop, boot, perm = study.draws
    projection, score, calc, z = estimate(x, w, variables.to_numpy(float))
    people = calc(drop)
    idx = ref.columns.get_loc(ev.PRIMARY)
    direct = ref.columns.get_loc("direct")
    if alloc is not None:
        counts, total = az.exact(z, *alloc)
        p = counts / total
    elif perm is not None:
        p = (1 + (abs(perm @ z) >= abs(projection) - 1.0e-13).sum(0)) / (1 + len(perm))
    else:
        p = None
    draws = calc(boot) if boot is not None else None
    for i, m in enumerate(ref.columns):
        lower, upper = (
            (np.nan, np.nan)
            if draws is None
            else np.quantile(draws[:, i], [0.025, 0.975])
        )
        cut, top = (
            (np.nan, np.nan)
            if draws is None
            else np.quantile(draws[:, idx] - draws[:, i], [0.025, 0.975])
        )
        yield {
            "series": study.series,
            "key": study.key,
            "subset": study.subset,
            "treated": study.n1,
            "control": study.n0,
            "panel": panel,
            "genes": len(genes),
            "rule": m,
            "projection": projection[i],
            "score": score[i],
            "low": lower,
            "high": upper,
            "p": np.nan if p is None else p[i],
            "person_min": people[:, i].min(),
            "person_max": people[:, i].max(),
            "gain_over_direct": score[i] - score[direct],
            "primary_gain": score[idx] - score[i],
            "gain_low": cut,
            "gain_high": top,
        }


def run(src, disarm, trial, check=False):
    d, _ = ev.axes(c.matrices(src))
    ref = val.average_by_fold(d, 12)[ev.TESTS]
    v = a.read("symbols.csv")
    panel = v.loc[v.primary, "gene"]
    results = []
    for q, alloc in cases(src, disarm, trial):
        all_genes = ref.index.intersection(q.data.columns, sort=False)
        main = all_genes.intersection(panel, sort=False)
        if len(all_genes) < 5000 or len(main) < 600:
            raise ValueError("Insufficient genes")
        for key, genes in [("861", main), ("shared", all_genes)]:
            results.extend(compare(q, alloc, ref, key, genes))
    data = pd.DataFrame(results)
    if (
        data.key.nunique() != 12
        or data.duplicated(["key", "subset", "panel", "rule"]).any()
    ):
        raise ValueError("Missing study")
    c.save("treatment.csv.gz", data, check)
    print("Verified", len(data), "comparison rows")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for folder in ("src", "disarm", "trial"):
        p.add_argument(folder, type=Path)
    p.add_argument("--check", action="store_true")
    arg = p.parse_args()
    run(arg.src, arg.disarm, arg.trial, arg.check)

"""Exact-pair hit rates and paired cluster uncertainty on the locked rankings."""

import argparse

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score

from chemistry import HERE, output
from predict import METHODS, SEED, choose, picks


def weighted_ap(y, score, weights):
    # Average precision with a common precision threshold for each tied score.
    order = np.argsort(-score, kind="stable")
    last = np.r_[np.flatnonzero(np.diff(score[order])), len(y) - 1]
    counted = weights[:, order]
    hits = (counted * y[order]).cumsum(axis=1)[:, last]
    total = counted.cumsum(axis=1)[:, last]
    precision = np.divide(hits, total, where=total > 0, out=np.zeros(hits.shape))
    area = (precision * np.diff(hits, axis=1, prepend=0)).sum(1)
    return np.divide(
        area, hits[:, -1], where=hits[:, -1] > 0, out=np.full(len(area), np.nan)
    )


def bootstrap(a, draws=10000):
    gen = np.random.default_rng(SEED)
    labels, idx = np.unique(a.cluster, return_inverse=True)
    n = len(labels)
    y = a.confirm.to_numpy(dtype=int)
    series = []
    for i in range(0, draws, 125):
        count = gen.multinomial(n, np.full(n, 1 / n), size=min(125, draws - i))
        weights = count[:, idx]
        series.append(
            np.column_stack([weighted_ap(y, a[k].to_numpy(), weights) for k in METHODS])
        )
    return np.concatenate(series)


def metrics(a, domain):
    total = int(a.confirm.sum())
    rows = []
    for method in METHODS:
        top = picks(a, method, False)
        distinct = picks(a, method, True)
        hits = int(top.confirm.sum())
        y = a.confirm.to_numpy(dtype=int)
        ap = average_precision_score(y, a[method])
        assert np.isclose(
            ap, weighted_ap(y, a[method].to_numpy(), np.ones((1, len(a)), dtype=int))[0]
        )
        row = {
            "domain": domain,
            "method": method,
            "n": len(a),
            "clusters": a.cluster.nunique(),
            "passing": total,
            "ap": ap,
            "hits": hits,
            "recall5": hits / total,
            "clusters5": top.cluster.nunique(),
            "distinct_hits": int(distinct.confirm.sum()),
            "I_covered": int(top.covers_I.sum()),
            "I_hits": int(top.clears_I.sum()),
            "plus5_covered": int(top.covers_full.sum()),
            "plus5_hits": int(top.clears_full.sum()),
        }
        if method != "nearest_active":
            for enzyme in ["six", "one"]:
                row["mae_" + enzyme] = abs(a[enzyme] - a[method + "_" + enzyme]).mean()
        rows.append(row)
    return pd.DataFrame(rows).set_index("method")


def stats(table, domain):
    result = metrics(table, domain)
    draws = bootstrap(table)
    usable = np.isfinite(draws).all(1)
    ri = METHODS.index("ridge")
    for k, name in enumerate(METHODS):
        if name == "ridge":
            continue
        delta = draws[usable, ri] - draws[usable, k]
        result.loc[name, "ridge_minus_method"] = (
            result.loc["ridge", "ap"] - result.loc[name, "ap"]
        )
        result.loc[name, ["lo", "hi"]] = np.quantile(delta, [0.025, 0.975])
    return result.assign(bootstrap_n=usable.sum()).reset_index()


def curves(later, base):
    partial = pd.read_csv(HERE / "curve_predictions.csv.gz")
    sets = []
    info = later[
        [
            "key",
            "cluster",
            "six",
            "one",
            "confirm",
            "covers_I",
            "clears_I",
            "covers_full",
            "clears_full",
        ]
    ]
    for (pct, rep, n), sub in partial.groupby(["fraction", "rep", "n"]):
        assert set(sub.key) == set(info.key)
        x = sub.merge(info, validate="1:1", on="key")
        sets.append(
            metrics(x, "full").reset_index().assign(fraction=pct, rep=rep, n_train=n)
        )
    sets.append(
        base.loc[base.domain.eq("full")].assign(
            fraction=100,
            rep=0,
            n_train=int(pd.read_csv(HERE / "clusters.csv").iloc[0].parents),
        )
    )
    all_fits = pd.concat(sets, ignore_index=True)
    cols = ["ap", "hits", "recall5", "distinct_hits", "mae_six", "mae_one"]
    return (
        all_fits.groupby(["method", "fraction", "n_train"])[cols].mean().reset_index()
    )


def main(write):
    scores = pd.read_csv(HERE / "predictions.csv")
    held = pd.read_csv(HERE / "measured.csv")
    output(choose(scores), "picks", False)
    pair = scores.merge(
        held,
        on=["key", "phase", "name", "molecule"],
        how="outer",
        validate="1:1",
        indicator=True,
    )
    assert pair._merge.eq("both").all()
    later = pair.loc[pair.phase.eq("later")].copy()
    assert later.confirm.notna().all()
    later.confirm = later.confirm.astype(int)
    base = pd.concat(
        [stats(later, "full"), stats(later.loc[later.similarity < 0.6], "distant")],
        ignore_index=True,
    )
    output(base, "metrics", write)
    output(curves(later, base), "learning", write)
    top = pd.read_csv(HERE / "picks.csv").merge(
        held, on=["key", "molecule"], validate="m:1"
    )
    assert len(top) == 80
    output(
        top[
            [
                "domain",
                "method",
                "distinct",
                "position",
                "key",
                "molecule",
                "cluster",
                "confirm",
                "six",
                "one",
                "clears_pair",
                "covers_I",
                "clears_I",
                "covers_full",
                "clears_full",
            ]
        ],
        "retained",
        write,
    )
    panel = pair.loc[
        pair.phase.eq("panel"),
        [
            "name",
            "similarity",
            "seen_scaffold",
            "ridge_six",
            "ridge_one",
            "ridge",
            "six",
            "one",
            "papers",
            "documents_pass",
            "confirm",
            "clears_pair",
            "clears_I",
            "clears_full",
        ],
    ].copy()
    for label in ["ridge_six", "ridge_one", "six", "one"]:
        panel[label + "_nm"] = 10 ** panel.pop(label)
    output(panel, "comparators", write)
    print("Held compounds per domain", base.groupby("domain").n.max().to_dict())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    main(p.parse_args().write)

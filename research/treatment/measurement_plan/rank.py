"""Reapply the two saved proposals and four reference rules before any new target audit."""

import argparse
import json

import numpy as np
import pandas as pd

from common import (
    BUDGET,
    HEAD,
    MISSING,
    MODELS,
    PAIR,
    PINS,
    SEEDS,
    fingerprint,
    keymerge,
    load,
    publish,
    same,
    source,
)


def predict(root, x, cols):
    fit = root / "paired_levels"
    for seed in [22, 251]:
        stamp = json.loads((fit / f"training_{seed}.json").read_text())
        if (stamp["seed"], stamp["recipe"], stamp["release"]) != (
            seed,
            "unified_v17",
            "0.18.1",
        ):
            raise ValueError("Unknown search")
    t = load(fit / "transforms.csv").set_index("feature").loc[cols]
    w = load(fit / "weights.csv").set_index("method")
    r = load(fit / "ridge.csv").set_index("model")
    raw = x[cols].to_numpy()
    z = (raw - t["mean"].to_numpy()) / t.scale.to_numpy()
    y = x[["Mean", "Median"]].copy()
    for model in SEEDS:
        y[model] = z @ w.loc[model, cols].to_numpy()
    for model in MODELS[2:4]:
        y[model] = raw @ r.loc[model, cols].to_numpy() + r.loc[model, "intercept"]
    if not np.isfinite(y.to_numpy()).all():
        raise ValueError("Unscored pair")
    return y[MODELS]


def ordering(x):
    v = x.copy()
    for rule in MODELS:
        u = x.sort_values([rule, "key"], ascending=[False, True])
        v[HEAD + rule] = v.key.map(dict(zip(u.key, range(1, len(u) + 1), strict=True)))
    return v


def rank(d, check):
    base, make = source(d)
    f = base / "paired_levels"
    old = load(f / "features.csv")
    old = old[old.scope.eq("all")].reset_index(drop=True)
    train = old.panel.eq(make.TRAIN)
    a = old[~train].reset_index(drop=True)
    k = ["panel", "key"]
    expected = load(f / "predictions.csv.gz").set_index(k)
    repeat = predict(base, a, make.VARS)
    if not expected.index.is_unique or set(expected.index) != set(a.set_index(k).index):
        raise ValueError("Prior predictions")
    same(repeat.to_numpy(), expected.loc[a.set_index(k).index, MODELS].to_numpy())
    files = base / "matched_cells"
    lines = load(files / "lines.csv.gz")
    lines = lines[lines.purpose.eq("blood") & lines.scope.eq("all")]
    source_features = make.measures(lines.assign(purpose="benchmark"))
    gaps = load(files / "gaps.csv")
    g = gaps[gaps.lab.eq(MISSING) & gaps.blood_lines.ge(3)].rename(
        columns={"blood_low": "low", "blood_high": "high"}
    )
    if not g.key.is_unique or g.target_also.ge(3).any():
        raise ValueError("Not an incomplete pair")
    t = keymerge(
        g[["key", "name", "low", "high", "blood_lines", "free_peak"]],
        source_features,
        PAIR,
    )
    if (
        not t.blood_lines.eq(t.n).all()
        or not (t.high.le(t.free_peak) & t.n.ge(3)).all()
    ):
        raise ValueError("Source coverage")
    same(t.Median, g.set_index("key").loc[t.key, "outside_observed_Median"])
    ids = load(base / "growth_transfer/families.csv").set_index("key")
    t["family"] = ids.loc[t.key, "family"].to_numpy()
    if (
        t.family.isna().any()
        or t.family.isin(old[train].family).any()
        or t.key.isin(old[train].key).any()
    ):
        raise ValueError("Listed family in development")
    y = predict(base, t, make.VARS)
    v = ordering(
        pd.concat(
            [t[["key", "name", "family", "low", "high", "n", "free_peak"]], y], axis=1
        )
    )
    if not v.key.is_unique or len(v) < BUDGET:
        raise ValueError("Incomplete list")
    v.insert(0, "disease", d)
    publish(d + "/predictions.csv", v.sort_values("key"), check)
    picks = v.melt(
        ["disease", "key", "name", "family", "low", "high"],
        [HEAD + m for m in MODELS],
        "rule",
        "rank",
    )
    picks = picks[picks["rank"] <= BUDGET].sort_values(["rule", "rank"])
    picks["rule"] = picks.rule.str.removeprefix(HEAD)
    publish(d + "/lists.csv", picks, check)
    publish(d + "/features.csv", t[["key", "low", "high", "n", *make.VARS]], check)
    inputs = (
        [
            f / s
            for s in [
                "features.csv",
                "predictions.csv.gz",
                "weights.csv",
                "ridge.csv",
                "transforms.csv",
                "training_22.json",
                "training_251.json",
                "make.py",
                "choose.py",
            ]
        ]
        + [files / s for s in ["lines.csv.gz", "gaps.csv", "fixed.py", "features.py"]]
        + [base / "growth_transfer/families.csv", base / "individual_wells/cutoffs.csv"]
    )
    publish(
        d + "/frozen.json",
        {
            "commit": PINS[d],
            "rechecked": len(a),
            "ranking": len(t),
            "families": t.family.nunique(),
            "known_training_drugs": sum(train),
            "input_files": {str(s.relative_to(base)): fingerprint(s) for s in inputs},
        },
        check,
    )
    print(
        d,
        len(a),
        "earlier rankings verified,",
        len(t),
        "new comparisons,",
        picks.key.nunique(),
        "distinct choices",
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("disease", choices=PINS)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    rank(args.disease, args.check)

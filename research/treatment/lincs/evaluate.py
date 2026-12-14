"""Evaluate the stored intervention lists after registration. No model selection."""

import argparse
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "morphology"))
from assess import adjudicate, average_precision, observed, rank_metrics
from kernels import SEED

from rank import (
    BASE,
    OUTCOMES,
    ROUND,
    SIM,
    Experiment,
    paths,
    register,
    write_or_check,
)


def results(disease, rows, threshold=0.7):
    out = adjudicate(disease, rows, threshold)
    if disease == "alz":
        needed = 2 - out.n_pass
        possible = 3 - out.available
        uncertain = needed.gt(0) & needed.le(possible)
        assert ((out.n_pass >= 2) == out.label.eq(1)).all()
        out.loc[uncertain, "slot"] = np.nan
    return out


def compare(g):
    m = rank_metrics(g)
    m["available_slots"] = g[g.selected].slot.notna().sum()
    m["hits_either"] = g[g.selected].label.sum()
    m["missing"] = g.label.isna().sum()
    m["mae_score"] = (
        (g.score - g.target).abs().mean()
        if g.rule.iloc[0] in (*BASE, *SIM, "image", "combined")
        else np.nan
    )
    return m


def report(y):
    return pd.DataFrame(
        [dict(rule=rule, **compare(g)) for rule, g in y.groupby("rule", sort=False)]
    )


def intervals(t, draws=10000):
    # Paired resampling of entire chemical families, conditioning on the forecasts.
    key = t[t.rule == "mix"].set_index("key").sort_index()
    n, which = key.family.nunique(), pd.factorize(key.family, sort=True)[0]
    rng = np.random.default_rng(SEED)
    sampled = rng.multinomial(n, np.full(n, 1 / n), size=draws)
    scores = {}
    for r, g in t.groupby("rule", sort=False):
        assert len(g) == len(key) == g.key.nunique() and set(key.index) == set(g.key)
        seen = g[g.label.notna()].sort_values("rank")
        i = key.index.get_indexer(seen.key)
        assert (i >= 0).all()
        np.testing.assert_array_equal(key.label.to_numpy()[i], seen.label)
        scores[r] = average_precision(seen.label.to_numpy(), sampled[:, which[i]])
    records = []
    for ref in (
        "mix",
        "plus_empirical",
        "plus_v17",
        "plus_separate",
        "chem_simulated",
        "both",
    ):
        if ref not in scores:
            continue
        for r, y in scores.items():
            ok = np.isfinite(y)
            assert np.array_equal(np.isfinite(scores[ref]), ok)
            d = scores[ref][ok] - y[ok]
            lo, med, hi = (
                np.percentile(d, [2.5, 50, 97.5]) if ok.any() else [np.nan] * 3
            )
            records.append(
                {
                    "reference": ref,
                    "rule": r,
                    "no_positive": 1 - ok.mean(),
                    "lower": lo,
                    "median": med,
                    "upper": hi,
                    "fraction_better": (d > 0).mean() if len(d) else np.nan,
                }
            )
    return pd.DataFrame(records)


def errors(d, t):
    records = []
    for r, x in t.groupby("rule", sort=False):
        for f in OUTCOMES[d]:
            if f not in x:
                continue
            v = (x[f] - x["seen_" + f]).dropna()
            if len(v):
                records.append(
                    {
                        "rule": r,
                        "output": f,
                        "n": len(v),
                        "mae": v.abs().mean(),
                        "rmse": np.sqrt(v.pow(2).mean()),
                        "bias": v.mean(),
                    }
                )
    return pd.DataFrame(records)


def overlap(t):
    groups = {r: g for r, g in t[t.selected].groupby("rule", sort=False)}
    rec = []
    for a, b in combinations(groups, 2):
        x, y = groups[a], groups[b]
        common = sorted(set(x.id) & set(y.id))
        rec.append(
            {
                "first": a,
                "second": b,
                "shared_parents": len(set(x.key) & set(y.key)),
                "shared_interventions": len(common),
                "both": "|".join(common),
            }
        )
    return pd.DataFrame(rec)


def rerank(x):
    y = x.sort_values(["rule", "rank"]).copy()
    y["rank"] = y.groupby("rule").cumcount() + 1
    y["selected"] = y["rank"].le(5)
    return y


def omit(t):
    # Difference when one family is left out of the evaluation set at a time.
    y = t[t.label.notna()].copy()
    out = []
    for name, g in y.groupby("rule", sort=False):
        z = g.sort_values("rank")
        group, labels = pd.factorize(z.family, sort=True)
        mask = group[None, :] != np.arange(len(labels))[:, None]
        ap = average_precision(z.label.to_numpy(), mask.astype(float))
        out.extend((name, k, v) for k, v in zip(labels, ap, strict=True))
    return pd.DataFrame(out, columns=["rule", "omitted", "ap"])


def learning(d, root, truth, main):
    src = pd.read_csv(root / "subsamples.csv.gz")
    all_rows = results(d, src.merge(truth, on="key", validate="m:1"))
    vals = []
    for (f, t, r), g in all_rows.groupby(["fraction", "trial", "rule"]):
        m = compare(g)
        vals.append(dict(rule=r, fraction=f, trial=t, **m))
    for r, g in main.groupby("rule"):
        vals.append(dict(rule=r, fraction=1.0, trial=0, **compare(g)))
    cols = ["mean_n", "hits", "unknown", "ap", "mae_score"]
    return pd.DataFrame(vals).groupby(["rule", "fraction"])[cols].mean().reset_index()


def export(root, main, write):
    ids = main[["id", "slot"]].drop_duplicates()
    assert ids.id.is_unique
    ids["outcome"] = np.select(
        [ids.slot.eq(1), ids.slot.eq(0)], ["pass", "fail"], default="unknown"
    )
    path = root.parents[1] / "rounds" / ROUND / "outcomes.csv"
    write_or_check(path, ids[["id", "outcome"]].sort_values("id"), write)


def run(d, root, write):
    data = pd.read_csv(root / "predictions.csv", dtype={"number": str})
    # Refuse edits to lists or forecast ranks after the initial registration.
    register(d, root, data[data.variant == "main"], False)
    full = Experiment.build(d, root, "connectivity")
    truth = observed(full)
    comp = {}
    for k, y in data.groupby("variant", sort=False):
        t = truth
        if k == "development":
            t = observed(Experiment.build(d, root, k))
        z = y.merge(t, on=["key", "number"], validate="m:1")
        assert len(z) == len(y)
        comp[k] = results(d, z)
    main = comp["main"]
    for r in ("structure3", "structure", "mix", "rna", "metadata"):
        x = main[main.rule == r].set_index("key")
        u = comp["expanded"]
        u = u[u.rule == r].set_index("key").loc[x.index]
        np.testing.assert_array_equal(x.score, u.score)
    if d == "osteo":
        for c in (0.60, 0.80):
            comp[f"cutoff_{c}"] = results(d, main, c)
        good = main[~main.mts_warning]
        if good.key.nunique() >= 5:
            comp["preserved_MTS"] = rerank(good)
    performance = pd.concat(
        [report(v).assign(variant=k) for k, v in comp.items()], ignore_index=True
    )
    write_or_check(root / "performance.csv", performance, write)
    write_or_check(root / "intervals.csv", intervals(main), write)
    write_or_check(root / "omitted.csv", omit(main), write)
    write_or_check(root / "errors.csv", errors(d, main), write)
    write_or_check(root / "overlap.csv", overlap(main), write)
    write_or_check(root / "observed.csv", truth, write)
    write_or_check(root / "learning.csv", learning(d, root, truth, main), write)
    write_or_check(root / "slots.csv", main[main.selected], write)
    export(root, main, write)
    print(
        d,
        performance.query("variant=='main'")[
            ["rule", "pool", "positives", "ap", "hits", "hit_families", "unknown"]
        ]
        .round(3)
        .to_string(index=False),
        flush=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    for d, f in paths().items():
        run(d, f, a.write)

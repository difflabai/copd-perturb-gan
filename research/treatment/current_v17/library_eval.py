"""Score an external library by compound, keeping 0.5 and 5 micromolar separate."""

import argparse

import numpy as np
import pandas as pd

import family_metrics as fm
import library_fit as fit
from library_fit import LEARN, L, P, save, stamp, table
from three_fit import method
from three_search import BASE, LOCAL, PG, RANDOM

PRIMARY = [fit.LOG, fit.RIDGE, BASE, RANDOM, LOCAL]
SECONDARY = [
    method("Without neural"),
    method("Without generated"),
    method("Without chemistry"),
    method("Pairs"),
]
SOURCE = L / "airway/complete.csv"
FOLLOW = P / "later.csv"
K = 5


def data(t):
    q = table(SOURCE)
    if not q.name.nunique() == 115 or set(q.um) != {0.5, 5.0}:
        raise ValueError("Different observations")
    x = t.copy()
    for dose, suffix in [(5.0, ""), (0.5, "_low")]:
        a = q[q.um == dose].set_index("name", verify_integrity=True).loc[x.name]
        if (
            not np.isfinite(a.z).all()
            or not a.hit.eq(a.z.gt(1.96)).all()
            or not a.suppressed.eq(a.z.lt(-1.96)).all()
        ):
            raise ValueError("Wrong endpoint")
        for field in ("z", "hit", "suppressed"):
            x[field + suffix] = a[field].to_numpy()
    x["both"] = x.hit & x.hit_low
    f = table(FOLLOW)
    if not f.name.isin(t.name).all():
        raise ValueError("Unknown follow-up")
    a = x.merge(f, on="name", how="left", validate="1:1")
    if not a.key.equals(t.key):
        raise ValueError("Lost compounds")
    return a.assign(fold=0)


def grade(x, z, c, subset, tag, n=10000):
    scenario, source, f = tag
    if not x.key.equals(z.key):
        raise ValueError("Library order")
    names = fit.methods(z)
    j = names.index(PG)
    scores = z[names].to_numpy(float)
    y = x.hit.to_numpy(bool)
    _, m, ix, stats = fm.fixed(x, scores, x.z.to_numpy(float), y, names, K)
    if subset == "All":
        fm.check_selected(x, names, ix, c.assign(fold=0))
    fam = x.family.to_numpy()
    count = np.array([len(set(fam[idx[y[idx]]])) for idx in ix.T])
    m["hit_families"] = count
    m["extra_families"] = count[j] - count
    m["additional"] = m.hits.iloc[j] - m.hits
    m["groups"] = [len(set(fam[idx])) for idx in ix.T]
    m["overlap"] = [len(set(ix[:, j]) & set(idx)) for idx in ix.T]
    edge = scores[ix[-1], np.arange(len(names))]
    m["tied"] = (scores == edge).sum(0)
    m["places"] = (scores[ix, np.arange(len(names))] == edge).sum(0)
    m["unknown"] = 0
    for v in ["hit_low", "both", "suppressed", "suppressed_low", "prior", "relative"]:
        m[v] = x[v].to_numpy(bool)[ix].sum(0)
    for v in ["fresh", "atp", "area", "colony", "barrier"]:
        m[v] = x[v].eq(1).to_numpy()[ix].sum(0)
        m[v + "_unknown"] = x[v].isna().to_numpy()[ix].sum(0)
    intervals = fm.uncertainty(x, y, stats, j, "family", True, n, 20261220, K)
    out = pd.concat([m, intervals], axis=1).assign(
        scenario=scenario, source=source, fraction=f, subset=subset
    )
    selected = x.iloc[ix.T.flatten()].reset_index(drop=True)
    loc = np.repeat(np.arange(len(names)), K)
    chosen = selected.assign(
        rule=np.array(names)[loc],
        rank=np.tile(np.arange(1, K + 1), len(names)),
        score=scores[ix.T.flatten(), loc],
        scenario=scenario,
        source=source,
        fraction=f,
        subset=subset,
    )
    return out, chosen


def decision(q):
    a = q[q.source.eq(LEARN[0]) & q.fraction.eq(1) & q.subset.eq("All")]
    z = (
        a[a.scenario.eq("strict")]
        .set_index("rule")
        .loc[PRIMARY + SECONDARY]
        .reset_index()
    )
    z["met"] = (z.additional >= 1) & (z.hits_gain_low > 0) & (z.extra_families >= 0)
    return z, {
        "advance": bool(z[z.rule.isin(PRIMARY)].met.all()),
        "primary": PRIMARY,
        "met": dict(zip(z.rule, z.met, strict=True)),
    }


def family_effect(x, z, n=10000):
    strict, full = (fit.slice_of(z, k, LEARN[0], 1.0) for k in ["strict", "all"])
    rules = fit.methods(full)
    scores = np.column_stack([strict[rules], full[rules]])
    y = x.hit.to_numpy(bool)
    _, rank = next(fm.ordered(x, scores, K))
    mass, codes = fm.resamples(x, "family", True, n, 20261220)
    hits, ok = fm.weighted_hits(mass, codes, y, [(0, rank)], K)
    b, a = np.split(hits[ok], 2, axis=1)
    low, high = np.quantile(a - b, [0.025, 0.975], axis=0)
    i, j = np.split(rank[:K], 2, axis=1)
    b0, a0 = y[i].sum(0), y[j].sum(0)
    return pd.DataFrame(
        {
            "rule": rules,
            "strict": b0,
            "all": a0,
            "gain": a0 - b0,
            "low": low,
            "high": high,
            "overlap": [len(set(u) & set(v)) for u, v in zip(i.T, j.T, strict=True)],
        }
    )


def run(check):
    t, z, c = fit.frozen()
    x = data(t)
    grades = []
    for tag in fit.catalog():
        u = fit.slice_of(z, *tag)
        chosen = fit.slice_of(c, *tag)
        for name, keep in [("All", x.test), ("Without familiar", ~x.prior)]:
            grades.append(
                grade(
                    x[keep].reset_index(drop=True),
                    u[keep].reset_index(drop=True),
                    chosen,
                    name,
                    tag,
                )
            )
    stats, top = [pd.concat(a, ignore_index=True) for a in zip(*grades, strict=True)]
    tests, d = decision(stats)
    d["inputs"] = {a.name: stamp(a) for a in [SOURCE, FOLLOW, P / "lock.json"]}
    d["sample"] = {
        "n": len(x),
        "positive": int(x.hit.sum()),
        "expected": float(5 * x.hit.mean()),
        "low": int(x.hit_low.sum()),
        "both": int(x.both.sum()),
    }
    y = pd.DataFrame({"id": fit.key(x), "outcome": np.where(x.hit, "pass", "fail")})
    for p, a in [
        ("observations.csv", x),
        ("results.csv.gz", stats),
        ("graded.csv.gz", top),
        ("tests.csv", tests),
        ("relatives.csv", family_effect(x, z)),
        ("decision.json", d),
        (fit.ROUND / "outcomes.csv", y),
    ]:
        save(P / p, a, check)
    print(d["sample"], d["advance"], flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))

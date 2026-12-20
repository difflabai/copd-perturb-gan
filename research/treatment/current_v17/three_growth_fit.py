"""Use measured donor 1 or chemistry, lab and local neural features to rank donor 2a."""

import argparse
import json
from unittest.mock import patch

import numpy as np
import pandas as pd

import first_fit as f
import three_read as r
import three_search as s
from first_fit import FEATURES, HEAD, PG, SEARCH, TAIL, m
from three_base import HERE, D, L, P, save, stamp, table
from three_fit import FRAC, PER, method, slug
from three_read import META

OUT = P / "growth"
ROUND = HERE.parents[1] / "rounds/2026-12-20-airway-growth"
NEW = "Break ties with donor 1"
ARMS = {
    "All": [],
    "Pairs": [],
    "Without first": HEAD,
    "Pairs without first": HEAD,
    "Without generated": TAIL[-1:],
    "Without CellGemma": TAIL[-4:],
}
RAW = HEAD[0]


def study(t, data, lab, obs):
    if D != "copd" or not np.array_equal(t.key, data.key):
        raise ValueError("Require aligned airway panel")
    _a, b = r.read_context(t, "air")
    z = r.net.cf.unpack(b[:, 1]).astype(float).reshape(4, len(t) + 1, -1)
    delta = z[:, 1:] - z[:, [0]]
    delta[1:] -= delta[:1].copy()
    mat = {1: lab["chemical"], 4: lab["image"], 5: lab["rna"]}
    static = np.full((len(t), 16), np.nan)
    static[:, [6, 7]] = -data[["low", "high"]].to_numpy(float)
    for j, w in enumerate(delta):
        static[:, 8 + j * 2] = np.linalg.norm(w, axis=1)
        mat[9 + j * 2] = r.cosine(w)
    g = m.Study(
        t.family.to_numpy(), t.fold.to_numpy(), t.order.to_numpy(), static, mat, obs
    )
    g.validate()
    return g


def rank_inputs(x):
    return (
        x,
        np.stack([-abs(x - 1.96), (x > 1.96).astype(float)], axis=1),
        x.clip(-6.0, 6.0)[:, None],
    )


def fit_once(t, g, info, k, frac, y, refit, check):
    tr, te = g.split(k, frac)
    target = y > 1.96
    x, z, unscaled = f.design(g, info, tr, te, y, target)
    if not np.array_equal(unscaled[:, 0], info[0][te]):
        raise ValueError("Changed raw reading")
    v = t.iloc[te]
    q = v[["key", "fold"]].copy().assign(id=f.identifier(v), fraction=frac)[META]
    q[FEATURES] = z
    q[HEAD[:4]] = unscaled[:, :4]
    q["Scaled first"] = z[:, 0]
    q[f.EQUAL] = z.mean(1)
    q[f.RIDGE] = m.linear(x, target.astype(float), z)
    q[f.FULL] = f.logistic(x, target, z)
    q["Drug regression"] = f.logistic(x[:, 6:], target, z[:, 6:])
    weights = []
    stats = []
    for arm in ARMS if frac == 1 else ["All"]:
        label = "Pairs" if arm.startswith("Pairs") else "All"
        key = slug(arm, k, frac)
        meta = {
            "arm": arm,
            "fraction": frac,
            "fold": k,
            "panel": stamp(P / "panel.json"),
            "code": stamp(HERE / "three_growth_fit.py"),
            "plan": stamp(HERE / "THREE_GROWTH_PLAN.md"),
        }
        with patch.multiple(
            s, FEATURES=FEATURES, GROUPS=f.GROUPS, ARMS={label: ARMS[arm]}
        ):
            proposal, log = s.search(
                x,
                z,
                g.group[tr],
                g.family[tr],
                target,
                label,
                meta,
                OUT / "runs" / (key + ".json.gz"),
                refit,
                check,
            )
        stats.append(
            log.assign(
                fold=k, fraction=frac, arm=arm, run=key, train=len(tr), held=len(te)
            )
        )
        for rule in SEARCH:
            w = proposal[rule]
            if w[np.isin(FEATURES, ARMS[arm])].any():
                raise ValueError("Dropped weights")
            name = method(arm, rule)
            q[name] = z @ w
            weights.append(
                dict(
                    rule=name,
                    fold=k,
                    fraction=frac,
                    run=key,
                    **dict(zip(FEATURES, w, strict=True)),
                )
            )
        print(D, key, len(tr), len(te), flush=True)
    q[NEW] = q[PG]
    return q, pd.concat(stats, ignore_index=True), pd.DataFrame(weights)


def order(q, rule, percentile=False):
    field = "fractional" if percentile else rule
    v = q
    if percentile:
        v = q.assign(
            fractional=q.groupby("fold")[rule].rank(pct=True, method="average")
        )
    cols = [field, RAW, "key"] if rule == NEW else [field, "key"]
    return v.sort_values(cols, ascending=[False] * (len(cols) - 1) + [True])


def choices(z, t):
    rows = []
    picks = {}
    for frac in FRAC:
        q = z[z.fraction.eq(frac)]
        if (
            not np.array_equal(t.key, q.key)
            or not np.array_equal(t.fold, q.fold)
            or not np.array_equal(q.id, f.identifier(t))
        ):
            raise ValueError("Wrong order or fold")
        for name in [k for k in q if k not in META and not q[k].isna().all()]:
            if not np.isfinite(q[name]).all():
                raise ValueError("Missing score")
            ids = []
            for k in range(4):
                v = q[q.fold.eq(k)]
                keep = order(v, name).head(PER)
                if len(keep) != PER:
                    raise ValueError("Below budget")
                edge = keep[name].iloc[-1]
                ids += keep.id.tolist()
                rows.append(
                    keep[META].assign(
                        rule=name,
                        score=keep[name],
                        position=np.arange(1, PER + 1),
                        ties=v[name].eq(edge).sum(),
                        places=keep[name].eq(edge).sum(),
                    )
                )
            if frac == 1:
                picks[name] = ids
    return pd.concat(rows, ignore_index=True), picks


def receipt():
    files = [
        HERE / k
        for k in (
            "three_growth_fit.py",
            "THREE_GROWTH_PLAN.md",
            "three_search.py",
            "three_read.py",
            "three_net.py",
            "three_fit.py",
            "first_fit.py",
            "controller_fit.py",
            "warning_model.py",
            "mixture_rules.py",
        )
    ]
    files.extend(
        [
            L / "measurement_plan/proposal_model.py",
            L / "repurpose/release.py",
            P / "panel.json",
            P / "cell/receipt.json",
            ROUND / "picks.json",
            ROUND / "round.json",
        ]
    )
    files.extend(
        [
            OUT / n
            for n in ("weights.csv", "scores.csv.gz", "training.csv", "choices.csv.gz")
        ]
    )
    runs = {p.name: stamp(p) for p in sorted((OUT / "runs").glob("*.json.gz"))}
    if set(runs) != {
        slug(a, k, frac) + ".json.gz"
        for k in range(4)
        for frac in FRAC
        for a in (ARMS if frac == 1 else ["All"])
    }:
        raise ValueError("Incomplete runs")
    return {"files": {p.name: stamp(p) for p in files}, "runs": runs}


def frozen():
    t, data, _, _ = r.locked()
    if receipt() != json.loads((OUT / "lock.json").read_text()):
        raise ValueError("Predictions changed")
    z = table(OUT / "scores.csv.gz")
    q, b = choices(z, t)
    save(OUT / "choices.csv.gz", q, True)
    save(ROUND / "picks.json", b, True)
    return t, data, z, q


def run(only, refit, check):
    t, data, lab, obs = r.locked()
    g = study(t, data, lab, obs)
    info = rank_inputs(data.donor1.to_numpy(float))
    rows = []
    for k in only if only else range(4):
        for frac in FRAC:
            tr, _ = g.split(k, frac)
            rows.append(
                fit_once(
                    t, g, info, k, frac, data.donor2a.to_numpy(float)[tr], refit, check
                )
            )
    if only:
        return
    z, stat, weights = [
        pd.concat(q, ignore_index=True) for q in zip(*rows, strict=True)
    ]
    z = z.sort_values(["fraction", "key"], ignore_index=True)
    q, b = choices(z, t)
    info = {
        "title": "COPD · second airway donor on the shared list",
        "endpoint": "Higher four-day airway growth reporter in donor 2a. No claim of repair.",
        "source": "research/treatment/current_v17/THREE_GROWTH_PLAN.md",
        "design": "Five per held group. One donor available where stated. 774 shared compounds.",
    }
    for fn, val in [
        ("scores.csv.gz", z),
        ("choices.csv.gz", q),
        ("training.csv", stat),
        ("weights.csv", weights),
        (ROUND / "round.json", info),
        (ROUND / "picks.json", b),
    ]:
        save(OUT / fn, val, check)
    save(OUT / "lock.json", receipt(), check)
    frozen()
    print(D, len(b), "growth rankings", flush=True)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--only", type=int, nargs="+", choices=range(4))
    a.add_argument("--refit", action="store_true")
    a.add_argument("--check", action="store_true")
    run(**vars(a.parse_args()))

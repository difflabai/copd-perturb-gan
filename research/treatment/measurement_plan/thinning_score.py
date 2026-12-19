"""How much ranking accuracy do we lose by dropping the same number of amounts?"""

import argparse

import numpy as np
import pandas as pd

import batch_control as bc
import batch_freeze as bf
import batch_inputs as bi
import batch_learn as bl
import batch_score as bs
import expanded_score as es
import head_check as hc
import matching_search as ms
import proposal_model as pm
import proposal_score as ps
import thinning as th
import thinning_freeze as tf
from common import PINS, load, publish
from head_inputs import PRIMARY

MEANS = [k + "-average" for k in th.KINDS]
VIEWS = [*bf.VIEWS, *th.DRAWS]
PG = [bl.name(bc.ORIGINAL, ms.GAN, s) for s in pm.SEEDS]
NAMES = bs.methods([bc.ORIGINAL])


def all_inputs(d):
    a, b = bf.frozen(d)
    return {
        bi.ALL: a,
        bf.CLEAN: b,
        **{draw: tf.frozen(d, draw, b) for draw in th.DRAWS},
    }


def info(d, tables):
    records = []
    for draw in th.DRAWS:
        folder = th.OUT / draw / d
        support = load(folder / "support.csv")
        groups = load(folder / "stages.csv")
        z = tables[draw]
        row = groups.merge(support, on="group", validate="m:1")
        if not row.rows.equals(row.kept) or len(row) != len(th.PARTS) * len(
            bl.mp.STAGES
        ):
            raise ValueError("Wrong number of amounts")
        row["supported"] = row.group.map(z.groupby("block").supported.sum())
        row["disease"] = d
        row["draw"] = draw
        records.append(row)
    return pd.concat(records, ignore_index=True)


def questions(d, tables):
    y = ps.prior(hc.OUT / d / "pairs.csv")
    q = y[y.rule.eq(PRIMARY)].reset_index(drop=True)
    keys = list(load(hc.OUT / d / "design.csv"))
    for t in tables.values():
        ps.clean(q, t, keys)
    data = bs.credit(
        q,
        list(tables.values()),
        list(tables),
        {k: [bc.ORIGINAL] for k in tables},
        "minimum_order",
    )
    valid = q.minimum_order.ne(0)
    versions = {}
    for v in VIEWS:
        z = data.loc[valid, bs.columns(v, NAMES)].reset_index(drop=True)
        z.columns = NAMES
        versions[v] = z
    for kind, name in zip(th.KINDS, MEANS, strict=True):
        versions[name] = sum(versions[f"{kind}-{s}"] for s in th.SEEDS) / len(th.SEEDS)
    return q, valid, versions


def evaluate(d, tables):
    support = info(d, tables)
    q, valid, by_view = questions(d, tables)
    index, draw = hc.sample([*q.family_a, *q.family_b])
    known = pd.concat(by_view, axis=1)
    mask = known.notna().all(axis=1)
    y = q[valid].reset_index(drop=True)
    selected = y[mask].reset_index(drop=True)
    coverage = []
    for v, z in by_view.items():
        for name in NAMES:
            x = z[name]
            coverage.append(
                {
                    "disease": d,
                    "view": v,
                    "method": name,
                    "total": len(q),
                    "usable": len(y),
                    "predictions": x.notna().sum(),
                    "complete": mask.sum(),
                    "lower": x.fillna(0).mean(),
                    "upper": x.fillna(1).mean(),
                }
            )
    results = []
    diffs = []
    if len(selected) == 0:
        return support, coverage, results, diffs
    values = known.loc[mask].to_numpy()
    g = pd.DataFrame(
        np.sort(selected[["family_a", "family_b"]].to_numpy(), axis=1),
        columns=["a", "b"],
    )
    size = g.groupby(["a", "b"]).a.transform("size").to_numpy()
    for weighting, w in [("drugs", np.ones(len(g))), ("families", 1.0 / size)]:
        n, est = es.evaluate(selected, values, w / w.sum(), index, draw)
        lookup = dict(zip(known.columns, est.T, strict=True))
        base = {
            "disease": d,
            "weight": weighting,
            "total": len(q),
            "usable": len(y),
            "comparisons": len(g),
            "families": len(set(selected.family_a) | set(selected.family_b)),
            "pairs": n,
        }
        for (v, k), x in lookup.items():
            row = {**base, "view": v, "method": k}
            results.append({**row, "accuracy": x[0], **hc.limits(x[1:])})
            for ref in bf.VIEWS:
                if v == ref:
                    continue
                delta = x - lookup[ref, k]
                diffs.append(
                    {**row, "vs": ref, "gain": delta[0], **hc.limits(delta[1:])}
                )
    return support, coverage, results, diffs


def decision(d, weight, changes, support):
    g = changes[
        changes.disease.eq(d)
        & changes.weight.eq(weight)
        & changes.method.isin(PG)
        & changes.vs.eq(bf.CLEAN)
    ]
    valid = g[g.view.isin(MEANS)]
    repeated = g[g.view.isin(th.DRAWS)]
    labels = support[support.disease.eq(d)]
    r = {
        "complete": len(valid) == len(MEANS) * len(PG)
        and len(repeated) == len(th.DRAWS) * len(PG)
        and g.comparisons.eq(g.usable).all(),
        "enough": len(g) > 0 and g.families.ge(30).all(),
        "randomized": len(labels) > 0 and labels.overlap.gt(0).all(),
        "higher": len(repeated) > 0 and repeated.gain.gt(0).all(),
        "positive_lower": len(valid) > 0 and valid.lo.gt(0).all(),
    }
    return {"disease": d, "weight": weight, **r, "larger_than_random": all(r.values())}


def run(check):
    forecasts = {d: all_inputs(d) for d in PINS}
    support = []
    coverage = []
    results = []
    changes = []
    for d, tables in forecasts.items():
        s, c, r, h = evaluate(d, tables)
        support.append(s)
        coverage.extend(c)
        results.extend(r)
        changes.extend(h)
    details = pd.concat(support, ignore_index=True)
    diffs = pd.DataFrame(changes)
    decisions = pd.DataFrame(
        [decision(d, w, diffs, details) for d in PINS for w in ("drugs", "families")]
    )
    for k, x in [
        ("support", details),
        ("coverage", pd.DataFrame(coverage)),
        ("results", pd.DataFrame(results)),
        ("changes", diffs),
        ("decisions", decisions),
    ]:
        publish(th.OUT / (k + ".csv"), x, check)
    print(decisions.to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    run(p.parse_args().check)

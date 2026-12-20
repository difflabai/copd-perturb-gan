"""Check all held-out series, sample-size and replicate forecasts against the same readings."""

import argparse

import numpy as np
import pandas as pd
from scipy.stats import rankdata

import bronchial_eval as prev
import response_fit as f
from response_fit import MAIN, ROOT, ROUND, m, s


def rule(k, arm=m.FULL):
    return arm + " / " + k


SEEDS = [MAIN + " " + str(k) for k in m.m.SEEDS]
ABLATIONS = [rule(m.PG, arm) for arm in [m.NO_CELL, m.NO_GEN]]
COMPARE = [
    m.DIRECT[0],
    m.DIRECT[2],
    *m.RNA,
    m.CHEM,
    m.LAB,
    m.COMBO,
    *(
        rule(k)
        for k in [m.FIXED, m.EXAMPLES, m.FORCED, m.RANDOM, m.LOCAL, m.REG, m.MEAN]
    ),
]
CAUTIONS = [
    "direct_both",
    "joint",
    "processing",
    "stable",
    "cilia",
    "cilia_all",
    "two_levels",
]


def pairs(hit, group, family):
    ok = (group[:, None] == group) & (family[:, None] != family)
    a, b = np.where(ok & hit[:, None] & ~hit)
    if not len(a):
        raise ValueError("No different-family pairs with both outcomes")
    return a, b


def association(x, y):
    def unit(v):
        a = rankdata(v, axis=0)
        z = a - a.mean(0)
        n = np.linalg.norm(z, axis=0)
        return np.divide(z, n, out=np.full_like(z, np.nan), where=n != 0)

    return unit(x).T @ unit(y)


def score(q, labels, n=prev.DRAW, primary=MAIN):
    rules = f.rules(q)
    a = q[rules].to_numpy()
    g = q.fold.to_numpy()
    y = labels.reading.to_numpy()
    hit = y > 0
    i, j = pairs(hit, g, q.family.to_numpy())
    h = prev.credit(a[i] - a[j])
    # A family is drawn once per resample and carries the same multiplicity into both series.
    samples = prev.boot(q.family.to_numpy(), i, j, h, n)
    own = rules.index(primary)
    diff = samples[:, own, None] - samples
    val = h.mean(0)
    result = pd.DataFrame(
        {
            "rule": rules,
            "ordering": val,
            "pairs": len(i),
            "draws": len(samples),
            "gain": val[own] - val,
        }
    )
    result["low"], result["high"] = prev.ci(samples)
    result["gain_low"], result["gain_high"] = prev.ci(diff)
    detail = []
    for k, series in enumerate(f.data.SERIES):
        sub = q[q.fold.eq(k)]
        ok = g == k
        if not (g[i] == k).any():
            raise ValueError("No pairs for " + series)
        mlen = hit[ok].sum()
        acc = h[g[i] == k].mean(0)
        part = pd.DataFrame(
            {
                "rule": rules,
                "series": series,
                "n": len(sub),
                "family": sub.family.nunique(),
                "positives": mlen,
                "ordering": acc,
                "expected": m.PER_SERIES * mlen / len(sub),
                "rho": association(a[ok], y[ok]),
            }
        )
        for j, key in enumerate(rules):
            sel = sub.sort_values([key, "key"], ascending=[False, True]).iloc[
                : m.PER_SERIES
            ]
            top = labels.loc[sel.index]
            row = {
                "hits": top.reading.gt(0).sum(),
                "names": top.name.nunique(),
                "within": top.blood_check.eq("within").sum(),
                "plausible_and_stable": (
                    top.blood_check.eq("within") & top.stable
                ).sum(),
                **top[CAUTIONS].sum().to_dict(),
            }
            for label, count in row.items():
                part.loc[j, label] = count
        result[series] = acc
        detail.append(part)
    by = pd.concat(detail, ignore_index=True)
    out = result.merge(
        by.groupby("rule")[
            ["hits", "expected", "within", "plausible_and_stable", *CAUTIONS]
        ].sum(),
        on="rule",
        validate="1:1",
    )
    out["gain_hits"] = out.hits.iloc[own] - out.hits
    out["pass_basic"] = (
        out.ordering.ge(0.60)
        & out.low.gt(0.50)
        & out[list(f.data.SERIES)].gt(0.50).all(axis=1)
        & out.hits.ge(2 * out.expected)
    )
    return out, by


def gates(out):
    r = out.set_index("rule", verify_integrity=True)
    p = r.loc[MAIN]
    seed_ok = bool(r.loc[SEEDS, "ordering"].gt(0.5).all())
    basic = bool(p.pass_basic and seed_ok)
    checks = []
    for name in [*COMPARE, *ABLATIONS]:
        gains = r.loc[SEEDS, "ordering"] - r.at[name, "ordering"]
        advantage = bool(
            r.at[name, "gain_low"] > 0
            and r.at[name, "gain_hits"] >= 2
            and (gains > 0).all()
        )
        checks.append(
            {
                "rule": name,
                "gain": r.at[name, "gain"],
                "gain_low": r.at[name, "gain_low"],
                "gain_high": r.at[name, "gain_high"],
                "gain_hits": r.at[name, "gain_hits"],
                "seed_22": gains.iloc[0],
                "seed_251": gains.iloc[1],
                "advantage": advantage,
            }
        )
    audit = pd.DataFrame(checks)
    added = bool(basic and audit[audit.rule.isin(COMPARE)].advantage.all())
    return audit, {
        "seeds_above_chance": seed_ok,
        "useful": basic,
        "beat_controls": added,
        "contexts": bool(added and audit[audit.rule.isin(ABLATIONS)].advantage.all()),
    }


def run(check):
    t, z, board = f.frozen()
    reference = s.table(f.pred.OUT / "checks.csv").set_index(
        "id", verify_integrity=True
    )
    scores = []
    series = []
    for (state, fraction), part in z.groupby(["state", "fraction"]):
        q = part.reset_index(drop=True)
        order = pd.Index(t.key).get_indexer(q.key)
        if min(order) < 0 or not q.key.is_unique or len(order) != len(t):
            raise ValueError("Lost conditions")
        target = reference.loc[q.key].reset_index(drop=True)
        target["reading"] = f.target(t, order, state)
        if state == "mean":
            np.testing.assert_array_equal(target.direct_both, target.reading.gt(0))
        out, by = score(q, target)
        if len(out) != 65:
            raise ValueError("Missing rule")
        scores.append(out.assign(state=state, fraction=fraction))
        series.append(by.assign(state=state, fraction=fraction))
    totals = pd.concat(scores, ignore_index=True)
    table = totals[totals.state.eq("mean") & totals.fraction.eq(1)]
    audit, decision = gates(table)
    picks = board[board.state.eq("mean") & board.fraction.eq(1)].merge(
        reference, on="id", validate="m:1"
    )
    counts = picks.groupby("rule").direct_both.sum().sort_index()
    np.testing.assert_array_equal(counts, table.set_index("rule").hits.sort_index())
    labels = pd.DataFrame(
        {
            "id": t.key,
            "outcome": np.where(reference.loc[t.key, "direct_both"], "pass", "fail"),
        }
    )
    for path, v in [
        (ROOT / "scores_by_series.csv", pd.concat(series, ignore_index=True)),
        (ROOT / "evaluation.csv", totals),
        (ROOT / "contrasts.csv", audit),
        (ROOT / "decision.json", decision),
        (ROOT / "selected.csv.gz", picks),
        (ROUND / "outcomes.csv", labels),
    ]:
        s.save(path, v, check)
    print(decision, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    run(p.parse_args().check)

"""Test frozen, study-excluded airway scores in people who already have COPD."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata
from scipy.stats import t as student

import breathing_score as old
import former_data as fd
from control_v21 import read
from former_data import (
    AIR,
    BASES,
    BOTH,
    CURRENT,
    DRAWS,
    EX,
    EXTERNAL,
    FORMER,
    FULL,
    MAIN,
    MODEL,
    NOW,
    OPTIONS,
    PANELS,
    PRIMARY,
    RUNS,
    SEED,
)


def standard(x, axis):
    v = x - x.mean(axis=axis, keepdims=True)
    n = np.linalg.norm(v, axis=axis, keepdims=True)
    if not np.isfinite(n).all() or (n < 1.0e-12).any():
        raise ValueError("Invalid or constant vector")
    return v / n


def within(scores, y, male):
    return old.spearman(scores, y, np.where(male == 1, old.MALE, old.FEMALE))


def replicates(scores, y, male, n=DRAWS):
    """Resample people within each sex, recomputing ranks and tied values for every draw."""
    rng = np.random.default_rng(SEED)
    v = np.column_stack((y, scores))
    if (
        set(np.unique(male)) != {0, 1}
        or len(male) != len(v)
        or not np.isfinite(v).all()
    ):
        raise ValueError("Invalid samples")
    boot = np.zeros((n, scores.shape[1]))
    for group in (0, 1):
        ix = np.flatnonzero(male == group)
        order = rng.choice(ix, size=(n, len(ix)))
        for i in range(0, n, 100):
            u = standard(
                rankdata(v[order[i : i + 100]], axis=1, method="average"), axis=1
            )
            boot[i : i + 100] += np.einsum("ij,ijk->ik", u[:, :, 0], u[:, :, 1:]) / 2
    return boot


def partial(scores, y, male, m):
    pack = m.pack_years
    ok = pack.notna().to_numpy()
    sex = np.where(male == 1, old.MALE, old.FEMALE)
    if ok.sum():
        return (
            old.adjust(
                scores[ok], y[ok], sex[ok], m.age.to_numpy()[ok], pack.to_numpy()[ok]
            ),
            int(ok.sum()),
            "age and pack-years",
        )
    # Only the two context platforms lack individual smoking histories.
    x = np.column_stack((m.age, y, scores))
    centered = np.empty_like(x)
    for ix in old.blocks(sex):
        v = rankdata(x[ix], axis=0)
        centered[ix] = v - v.mean(0)
    z = standard(centered[:, 0], 0)
    p = centered[:, 1:]
    r = standard(p - np.outer(z, z @ p), 0)
    return r[:, 0] @ r[:, 1:], len(x), "age"


def idrow(scope, key):
    return {"scope": scope, "training": key[0], "method": key[1], "size": key[2]}


def compare(q, axes):
    scores, raw = q.scores(axes)
    meta = q.meta
    y = -meta.fev1_pct.to_numpy(float)
    male = meta.male.to_numpy(int)
    rs = within(scores, y, male)
    mean = rs.mean(0)
    r_raw = within(raw, y, male).mean(0)
    pooled = old.ranks(y) @ old.ranks(scores)
    adj, k, variables = partial(scores, y, male, meta)
    boot = replicates(scores, y, male)
    lo, hi = np.quantile(boot, [0.025, 0.975], axis=0)
    leave = []
    for i in range(len(y)):
        ok = np.arange(len(y)) != i
        leave.append(within(scores[ok], y[ok], male[ok]).mean(0))
    omit = np.stack(leave)
    rows = []
    differences = []
    j = list(axes).index(PRIMARY)
    for i, key in enumerate(axes):
        tag = dict(study=q.name, **idrow(q.source, key))
        rows.append(
            dict(
                **tag,
                n=len(y),
                women=int(sum(male == 0)),
                men=int(male.sum()),
                mean_rho=mean[i],
                lower=lo[i],
                upper=hi[i],
                female=rs[0, i],
                male=rs[1, i],
                pooled=pooled[i],
                unranked_input=r_raw[i],
                adjusted=adj[i],
                complete=k,
                covariates=variables,
                omit_min=omit[:, i].min(),
                omit_max=omit[:, i].max(),
            )
        )
        if i != j:
            delta = boot[:, j] - boot[:, i]
            a, b = np.quantile(delta, [0.025, 0.975])
            differences.append(dict(**tag, gain=mean[j] - mean[i], lower=a, upper=b))
    return rows, differences, scores


def decline(scores, c, loss, axes):
    # Higher loss means a more negative slope of FEV1.
    z = c[["age", "male", "pack_years", "fev1_pct"]].to_numpy(float)
    rows = []
    for i, key in enumerate(axes):
        x = scores[:, i]
        a = (x - x.mean()) / x.std(ddof=1)
        design = np.column_stack([np.ones(len(z)), a, z])
        if (
            not np.isfinite(design).all()
            or not np.isfinite(loss).all()
            or np.linalg.matrix_rank(design) != design.shape[1]
            or len(z) <= design.shape[1]
        ):
            raise ValueError("Invalid follow-up design")
        inv = np.linalg.pinv(design)
        effect = inv @ loss
        frac = 1 - (design * inv.T).sum(1)
        if np.min(frac) <= 1.0e-10:
            raise ValueError("Leverage of one")
        se = np.linalg.norm((loss - design @ effect) / frac * inv[1])
        radius = se * student.ppf(0.975, len(z) - design.shape[1])
        rows.append(
            dict(
                **idrow(EXTERNAL, key),
                n=len(z),
                loss_ml_per_year_per_sd=effect[1],
                se=se,
                lower=effect[1] - radius,
                upper=effect[1] + radius,
            )
        )
    return pd.DataFrame(rows)


def inhalers(genes, axes, trials):
    rows = []
    earlier = read(fd.bp.ROOT / "inhalers.csv")
    for scope in OPTIONS:
        for label, q in trials.items():
            values, boots, omit = fd.trial.contrast(q, genes, axes[scope])
            lo, hi = np.quantile(boots, [0.025, 0.975], axis=0)
            for i, key in enumerate(axes[scope]):
                v = dict(
                    **idrow(scope, key),
                    arm=q.key,
                    subset=q.subset,
                    active=q.n1,
                    control=q.n0,
                    cosine=values[i],
                    lower=lo[i],
                    upper=hi[i],
                    omit_min=omit[:, i].min(),
                    omit_max=omit[:, i].max(),
                )
                if scope == FULL and label not in (NOW, EX) and key == PRIMARY:
                    cols = ["cosine", "lower", "upper", "omit_min", "omit_max"]
                    ref = earlier[
                        earlier.arm.eq(label)
                        & earlier.trained_on.eq(fd.bp.FORMER)
                        & earlier.method.eq(MODEL)
                    ]
                    np.testing.assert_allclose(
                        ref[cols].to_numpy(),
                        [[v[c] for c in cols]],
                        atol=1.0e-11,
                        rtol=1.0e-11,
                    )
                rows.append(v)
    return pd.DataFrame(rows)


def check_frame(t, cohorts, keys, metrics):
    if (
        t.duplicated(keys).any()
        or not np.isfinite(t[metrics]).all().all()
        or set(t[keys[0]]) != set(cohorts)
    ):
        raise ValueError("Missing or inconsistent comparison")


def decision(people, gains, trials):
    keys = ["study", "training", "method", "size"]
    check_frame(
        people,
        PANELS,
        keys,
        ["mean_rho", "female", "male", "lower", "upper", "adjusted", "omit_min"],
    )
    check_frame(gains, PANELS, keys, ["gain", "lower", "upper"])
    check_frame(
        trials,
        OPTIONS,
        ["scope", "arm", "subset", *keys[1:]],
        ["cosine", "lower", "upper"],
    )
    expected = {(s, m, z) for s in fd.ad.SETS for m, z in fd.ad.PREDICTORS}

    def keys_match(t, correct):
        if set(t[keys[1:]].itertuples(index=False, name=None)) != correct:
            raise ValueError("Incomplete comparison")

    for name in PANELS:
        for table, correct in [(people, expected), (gains, expected - {PRIMARY})]:
            v = table[table.study.eq(name)]
            keys_match(v, correct)
            source = EXTERNAL if name.startswith(AIR + "_") else FULL
            if set(v.scope) != {source}:
                raise ValueError("Wrong source study")
    for scope in OPTIONS:
        sub = trials[trials.scope.eq(scope)]
        targets = {
            (fd.trial.BUD, "stratified"),
            (fd.trial.FLU, "everyone"),
            (fd.trial.BUD, NOW),
            (fd.trial.BUD, EX),
        }
        if set(zip(sub.arm, sub.subset)) != targets:
            raise ValueError("Missing inhaler group")
        for _, part in sub.groupby(["arm", "subset"]):
            keys_match(part, expected)
    primary = lambda t: t[
        t.method.eq(MODEL) & t["size"].eq("all") & t.training.eq(FORMER)
    ]
    out = []
    for name, scope in zip(MAIN, OPTIONS, strict=True):
        t = people[people.study.eq(name)]
        row = primary(t).iloc[0]
        seeds = t[t.method.isin(RUNS) & t["size"].eq("all") & t.training.eq(FORMER)]
        g = gains[gains.study.eq(name) & gains["size"].eq("all")]
        m = primary(trials[trials.scope.eq(scope)])

        def positive(sub, n):
            if len(sub) != n:
                raise ValueError("Missing comparison")
            return bool(sub.lower.gt(0).all())

        out.append(
            {
                "study": name,
                "scope": scope,
                "tracks": bool(
                    min(row.female, row.male, row.lower, row.adjusted, row.omit_min) > 0
                    and seeds.mean_rho.gt(0).all()
                ),
                "beats_baselines": positive(
                    g[g.method.isin(BASES) & g.training.eq(FORMER)], 3
                ),
                "beats_other_training": positive(
                    g[g.method.eq(MODEL) & g.training.isin([BOTH, CURRENT])], 2
                ),
                "full_trials": positive(
                    m[m.subset.isin(["stratified", "everyone"])], 2
                ),
                "former_trial": bool(m.loc[m.subset.eq(EX), "cosine"].item() > 0),
            }
        )
    table = pd.DataFrame(out)
    proceed = bool(table[["tracks", "full_trials", "former_trial"]].all().all())
    return table, pd.DataFrame(
        [
            {
                "warrants_new_test": proceed,
                "prefer_model": bool(proceed and table.beats_baselines.all()),
                "prefer_former": bool(proceed and table.beats_other_training.all()),
            }
        ]
    )


def run(src, disarm, raw, other, check):
    genes, axes, trials = fd.frozen(src, disarm)
    rows = []
    diffs = []
    future = None
    for generator in (fd.airway(src, genes), fd.tissue(raw, other, genes)):
        for q in generator:
            scores = axes[q.source]
            a, b, z = compare(q, scores)
            rows.extend(a)
            diffs.extend(b)
            if q.name == MAIN[1]:
                m, ix, loss = fd.later(src, genes, q)
                future = decline(z[ix], m, loss, scores)
            print(q.name, len(q.meta), flush=True)
    if future is None:
        raise ValueError("Missing later outcome")
    p = pd.DataFrame(rows)
    g = pd.DataFrame(diffs)
    tx = inhalers(genes, axes, trials)
    tests, final = decision(p, g, tx)
    for k, t in {
        "inventory": fd.inventory(),
        "breathing": p,
        "advantages": g,
        "decline": future,
        "inhalers": tx,
        "checks": tests,
        "decision": final,
    }.items():
        fd.save(k, t, check)
    print(tests.to_string(index=False))
    print(final.to_string(index=False))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for k in ("src", "disarm", "raw", "other"):
        cli.add_argument(k, type=Path)
    cli.add_argument("--check", action="store_true")
    a = cli.parse_args()
    run(a.src, a.disarm, a.raw, a.other, a.check)

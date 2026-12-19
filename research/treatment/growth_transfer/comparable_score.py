"""Grade the locked questions, their probability errors and fixed-budget follow-ups."""

import argparse
from functools import lru_cache

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score

import comparable_cells as c
import comparable_data as d
import comparable_freeze as f
import comparable_inputs as inputs
import comparable_outcomes as o
import comparable_search as search
from comparable_data import save, read, OUT

R = 10000
SEED = 20261219
SPLIT = "split"
FULL = "full"
REFS = ("earlier", "distinct")
SLICES = ["all", "within"]
PAIRED = "two-way"
SCENES = [(FULL, o.BOTH, list(inputs.PANELS)), (SPLIT, o.BOTH, [*REFS, f.AV])] + [
    (SPLIT, k, [*REFS, k]) for k in c.HALF
]
RESULT = o.RESULT
BOTH_AVERAGE = "mean error over held cell groups"
CV = "A or B"
SUMMARY = ["layout", "side", "test", "scope"]
SMALL = [f.SINGLE, f.STACK, f.WITHOUT, "Curve"]
FORMS = search.FORMS


def verify(t):
    if (
        t.id.duplicated().any()
        or t[f.BASE].isna().drop(columns="peak").any().any()
        or t.groupby("key").family.nunique().max() != 1
    ):
        raise ValueError("Malformed forecasts")
    entries = [k for k in t if k not in f.BASE]
    x = t[entries].drop(columns=f.RAW)
    if (
        not np.isfinite(x).all().all()
        or not x.ge(0).all().all()
        or not x.le(1).all().all()
    ):
        raise ValueError("Not probabilities")
    return entries


def combine(t, obs):
    methods = verify(t)
    q = t.merge(
        obs[["id", "warning", "outcome", "ptc", "n_ptc"]],
        on="id",
        how="left",
        validate="1:1",
    )
    u = o.prep(q)
    if not u.outcome.equals(q.outcome) or not u.warning.equals(q.warning.astype(float)):
        raise ValueError("Unknown result missing or inconsistent")
    return q, methods


@lru_cache(maxsize=32)
def forecasts(panel, frac):
    return read(o.PRED / f"{panel.replace(' ', '_')}_{frac}.csv.gz")


def unit(question, methods):
    """Weight equally across observed levels within drug, then equally across drugs."""
    y = question.warning.to_numpy()
    known = np.isfinite(y)
    w = 1 / question.loc[known].groupby("key").key.transform("size").to_numpy()
    values = question[methods].to_numpy()
    ix = f.ranks(question, values)
    chosen = y[ix]
    x = values[known]
    errors = (x - y[known, None]) ** 2
    raw = np.array([s in f.RAW for s in methods])
    error = (
        np.average(errors, axis=0, weights=w)
        if len(w)
        else np.full(len(methods), np.nan)
    )
    error[raw] = np.nan
    prevalence = np.average(y[known], weights=w) if len(w) else np.nan
    estimate = (
        np.average(x, axis=0, weights=w) if len(w) else np.full(len(methods), np.nan)
    )
    estimate[raw] = np.nan
    average = [
        average_precision_score(y[known], vec, sample_weight=w)
        if np.any(y[known] > 0)
        else np.nan
        for vec in x.T
    ]
    ok = question.loc[known]
    results = pd.DataFrame(
        dict(
            method=methods,
            rows=len(question),
            drugs=question.key.nunique(),
            families=question.family.nunique(),
            observed=len(ok),
            observed_drugs=ok.key.nunique(),
            observed_families=ok.family.nunique(),
            warnings=int(np.nansum(y)),
            warning_drugs=ok.loc[ok.warning.eq(1), "key"].nunique(),
            top=ix.shape[1],
            hits=np.nansum(chosen, axis=1).astype(int),
            unknown=np.isnan(chosen).sum(axis=1),
            in_range=question.within.to_numpy()[ix].sum(axis=1),
            hits_in_range=np.nansum(
                chosen * question.within.to_numpy()[ix], axis=1
            ).astype(int),
            brier=error,
            average_precision=average,
            observed_rate=prevalence,
            predicted_rate=estimate,
            gap=estimate - prevalence,
        )
    )
    e = pd.DataFrame(errors[:, ~raw], columns=np.array(methods)[~raw])
    e["family"] = ok.family.to_numpy()
    e["key"] = ok.key.to_numpy()
    return results, ix, e.groupby(["family", "key"]).mean()


def calibration(question, methods):
    obs = question[question.warning.notna()]
    y = obs.warning.to_numpy()
    w = 1 / obs.groupby("key").key.transform("size").to_numpy()
    rows = []
    for name in methods:
        if name in f.RAW:
            continue
        x = obs[name].to_numpy()
        labels = (x * 5).astype(int).clip(0, 4)
        for j in range(5):
            keep = labels == j
            if keep.any():
                rows.append(
                    {
                        "method": name,
                        "bin": j,
                        "min": j / 5,
                        "max": (j + 1) / 5,
                        "rows": keep.sum(),
                        "weight": w[keep].sum(),
                        "drugs": obs.key[keep].nunique(),
                        "expected": np.average(x[keep], weights=w[keep]),
                        "actual": np.average(y[keep], weights=w[keep]),
                    }
                )
    return pd.DataFrame(rows)


def check_picks(pick, group, methods, ix):
    if set(pick.method) != set(methods):
        raise ValueError("Methods lost")
    z = pick.sort_values("rank", kind="stable").set_index("method").loc[methods]
    if not np.array_equal(z.id.to_numpy(), group.id.to_numpy()[ix].ravel()):
        raise ValueError("Reranked predictions")
    if not np.array_equal(
        z.score.to_numpy(),
        group[methods].to_numpy()[ix, np.arange(len(methods))[:, None]].ravel(),
    ):
        raise ValueError("Score changed")
    return z.reset_index().merge(
        group[["id", "warning", "ptc", "outcome", "n_ptc"]],
        on="id",
        how="left",
        validate="m:1",
    )


def appraise(layout, side, lab, scope, panels, obs, picks, percent=100):
    meta = dict(layout=layout, side=side, test=lab, scope=scope)
    summary = []
    curves = []
    detail = []
    errors = {}
    counts = {}
    ids = None
    for panel in panels:
        t = forecasts(panel, percent)
        t = t[t.test.eq(lab)]
        if layout == SPLIT:
            common = forecasts(f.AV, 100)
            t = t[t.id.isin(common.id)]
        if scope == "within":
            t = t[t.within]
        q, methods = combine(t, obs)
        if ids is not None and ids != list(q.id):
            raise ValueError("Unpaired comparisons")
        ids = list(q.id)
        row, ix, err = unit(q, methods)
        summary.append(row.assign(panel=panel, percent=percent, **meta))
        if percent == 100:
            p = picks[
                (picks.layout == layout)
                & (picks.test == lab)
                & (picks.scope == scope)
                & (picks.panel == panel)
            ]
            detail.append(check_picks(p, q, methods, ix).assign(side=side))
            curves.append(calibration(q, methods).assign(panel=panel, **meta))
            errors[panel] = err
            counts[panel] = row.set_index("method").hits
    return pd.concat(summary, ignore_index=True), curves, detail, errors, counts


@lru_cache(maxsize=64)
def sampling(families):
    unique = sorted(set(families))
    rng = np.random.default_rng(SEED)
    n = len(unique)
    if not n:
        raise ValueError("No complete families")
    a = rng.multinomial(n, [1 / n] * n, R)
    # A family with several compounds is resampled as a block.
    return a[:, [unique.index(k) for k in families]]


def resample(deltas):
    a = sampling(tuple(deltas.index.get_level_values("family")))
    u = a @ deltas.to_numpy() / a.sum(axis=1, keepdims=True)
    return np.quantile(u, [0.025, 0.975], axis=0)


def comparisons(errors, counts, meta):
    delta = []
    names = []

    def add(kind, arm, a, panel, b):
        if a not in errors[arm] or b not in errors[panel]:
            return
        x, y = errors[arm][a], errors[panel][b]
        if not x.index.equals(y.index):
            raise ValueError("Changed compounds")
        u = counts[arm][a]
        v = counts[panel][b]
        names.append(
            dict(
                contrast=kind,
                panel=arm,
                method=a,
                reference=panel,
                control=b,
                n=len(x),
                families=x.index.get_level_values("family").nunique(),
                error=x.mean(),
                other_error=y.mean(),
                hits=u,
                other_hits=v,
                hit_change=u - v,
            )
        )
        delta.append((x - y).rename(len(delta)))

    for arm in errors:
        for form in FORMS:
            for seed in search.SEEDS:
                pg = f.title(form, seed)
                nameset = [
                    *SMALL,
                    *[f.title(form, seed, k) for k in [*search.OTHERS, search.MASK]],
                    f.EQUAL,
                ]
                for control in nameset:
                    add("generator", arm, pg, arm, control)
        if arm not in REFS:
            for m in [*f.BASIC, *f.candidates("original"), *f.candidates("fitted")]:
                for ref in REFS:
                    add("data", arm, m, ref, m)
        for a, b in [
            (f.STACK, f.WITHOUT),
            ("CellGemma generated", "CellGemma measured"),
            ("Curve", "Median"),
            (f.STACK, "Curve"),
            (f.STACK, f.SINGLE),
        ]:
            add("baseline", arm, a, arm, b)
    diff = pd.concat(delta, axis=1)
    if diff.isna().any().any():
        raise ValueError("Unpaired drug")
    lo, hi = resample(diff)
    return pd.DataFrame(names).assign(
        delta=diff.mean().to_numpy(), low=lo, high=hi, **meta
    )


def combine_split(a, b):
    # Keep drugs observed in both directions and give each side equal weight.
    common = a.index.intersection(b.index)
    if not len(common):
        raise ValueError("No common drug")
    shared = a.columns.intersection(b.columns)
    return (a.loc[common, shared] + b.loc[common, shared]) / 2


def two_way(by_side, lab, scope):
    a, ca = by_side["A"]
    b, cb = by_side["B"]
    errs = {}
    counts = {}
    for p in [*REFS, CV]:
        x, y = (p, p) if p != CV else c.HALF
        errs[p] = combine_split(a[x], b[y])
        counts[p] = (ca[x] + cb[y]) / 2
    return comparisons(
        errs, counts, dict(layout=SPLIT, side=PAIRED, test=lab, scope=scope)
    )


def evaluate(check):
    f.frozen()
    picks = read(o.PRED / "picks.csv.gz")
    obs = {key: read(OUT / RESULT / f"observed-{key}.csv") for key in (o.BOTH, *c.HALF)}
    summary = []
    detail = []
    curves = []
    contrasts = []
    for test in d.GROUPS:
        for scope in SLICES:
            by_side = {}
            for layout, side, panels in SCENES:
                if layout == SPLIT and test == d.FIRST:
                    continue
                for percent in inputs.FRACTIONS if layout == FULL else [100]:
                    arms = [
                        k
                        for k in panels
                        if percent == 100 or percent in inputs.sizes(k)
                    ]
                    row, cal, det, errors, hits = appraise(
                        layout, side, test, scope, arms, obs[side], picks, percent
                    )
                    summary.append(row)
                    if percent != 100:
                        continue
                    curves.extend(cal)
                    detail.extend(det)
                    contrasts.append(
                        comparisons(
                            errors,
                            hits,
                            dict(layout=layout, side=side, test=test, scope=scope),
                        )
                    )
                    if side in c.HALF:
                        by_side[side] = (errors, hits)
            if by_side:
                contrasts.append(two_way(by_side, test, scope))
            print(test, scope, flush=True)
    for filename, tables in [
        ("scores", summary),
        ("comparisons", contrasts),
        ("calibration", curves),
        ("picks", detail),
    ]:
        save(
            RESULT / (filename + ".csv.gz"), pd.concat(tables, ignore_index=True), check
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    search.worked()
    evaluate(p.parse_args().check)

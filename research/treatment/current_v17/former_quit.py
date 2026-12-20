"""Apply the fixed former-smoker airway adjustments to the same outside comparisons."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from scipy.stats import rankdata, spearmanr
from sklearn.metrics import roc_auc_score

import former_adjust as fa
import former_data as fd
import former_forecast as fc
import former_later as f
import former_score as score
import former_time as ft
from control_v21 import read

ORIG = "original"
MAIN = "quit"
ADJ = (ORIG, *fa.VARS)
ALL = [*ft.METHODS, *fd.RUNS, "step_750", "step_1500"]


def matched(c):
    a, b = [c.loc[c.copd == j, "years_quit"].to_numpy() for j in (0, 1)]
    lower = max(min(a), min(b))
    upper = min(max(a), max(b))
    d = np.abs(a[:, None] - b)
    rows = []
    for limit in (1, 2):
        # The large penalty prioritizes maximum cardinality before distance.
        i, j = linear_sum_assignment(np.where(d <= limit, d, (1 + d.max()) * len(c)))
        rows.append(
            {
                "years": limit,
                "cases": len(b),
                "controls": len(a),
                "common_span_years": max(0, upper - lower),
                "controls_in_overlap": ((a >= lower) & (a <= upper)).sum(),
                "cases_in_overlap": ((b >= lower) & (b <= upper)).sum(),
                "pairs": int((d[i, j] <= limit).sum()),
                "possible_pairs": int((d <= limit).sum()),
            }
        )
    return pd.DataFrame(rows)


def weights(panel, old):
    q = fa.frozen().loc[panel]
    if len(q) != fd.N:
        raise ValueError("Panel changed")
    return {
        (adj, k, "all"): (
            old[fd.FORMER, k, "all"]
            if adj == ORIG
            else -fd.ad.unit(q[adj + "_" + k].to_numpy())
        )
        for adj in ADJ
        for k in ALL
    }


def project(x, genes, axes):
    names = genes.intersection(x.columns, sort=False)
    if len(names) < 3000:
        raise ValueError("Small outside panel")
    matrix = np.stack(list(axes.values()))[:, genes.get_indexer(names)]
    values = x.loc[:, names].to_numpy()
    ranks = rankdata(values, axis=1, method="average") / len(names)
    raw = ranks @ fd.ad.unit(matrix).T
    return pd.DataFrame(
        raw, index=x.index, columns=pd.MultiIndex.from_tuples(axes)
    ), len(names)


def rhov(a, b):
    def normalize(r):
        r = rankdata(r, axis=-1)
        v = r - r.mean(axis=-1, keepdims=True)
        return v / np.linalg.norm(v, axis=-1, keepdims=True)

    return (normalize(a) * normalize(b)).sum(axis=-1)


def partial(v, t, m):
    u = np.column_stack([np.ones(len(t)), rankdata(m, axis=0)])

    def rem(x):
        r = rankdata(x)
        return r - u @ np.linalg.lstsq(u, r, rcond=None)[0]

    return np.corrcoef(rem(v), rem(t))[0, 1]


def smoking(src, genes, axes):
    studies = fd.a.source.load_data(src)
    m, x = studies["bronchial"]
    z, g = project(x, genes, axes)
    columns = m.status.eq("former")
    now = m.status.ne("former")
    y = m.status[now].eq("current")
    if columns.sum() != 31 or y.sum() != 52 or len(y) != 73:
        raise ValueError("Bad design")
    recent = -m.loc[columns, "months"].to_numpy()
    cov = m.loc[columns, ["age", "pack"]].to_numpy()
    boot = np.random.default_rng(ft.SEED).integers(0, 31, size=(ft.BOOT, 31))
    n, raw = studies["nasal"]
    zz, h = project(raw, genes, axes)
    order = n.sort_values("week")
    ix = order.groupby("id").head(1).sort_values("id")
    last = order.groupby("id").tail(1).sort_values("id")
    np.testing.assert_array_equal(ix.id, last.id)
    if not (len(ix) == 8 and ix.week.eq(0).all() and last.week.gt(0).all()):
        raise ValueError("Bad pairing")
    use = last.week.eq(24).to_numpy()
    if use.sum() != 6:
        raise ValueError("Unexpected completions")
    out = []
    for key in axes:
        a, b, _ = key
        v = z.loc[columns, key].to_numpy()
        lo, hi = np.quantile(rhov(v[boot], recent[boot]), [0.025, 0.975])
        # Positive when the score falls after quitting.
        d = zz.loc[ix.index, key].to_numpy() - zz.loc[last.index, key].to_numpy()
        out.append(
            {
                "adjustment": a,
                "method": b,
                "bronchial_genes": g,
                "n": 31,
                "recent_quitting": spearmanr(v, recent).statistic,
                "low": lo,
                "high": hi,
                "partial": partial(v, recent, cov),
                "smoking_auc": roc_auc_score(y, z.loc[now, key]),
                "nasal_genes": h,
                "paired": 8,
                "drops": (d > 0).sum(),
                "complete": 6,
                "drops_at_24": (d[use] > 0).sum(),
            }
        )
    return pd.DataFrame(out)


def held(c, risk, y, keys, src, folder):
    ids = f.groups(c)
    data = fd.a.rep.same_study(src)[0][0]
    future = []
    assoc = []
    for label in (f.FIRST, f.SECOND):
        ix = ids[label]
        vals = risk[ix]
        allx = c.iloc[ix][fc.BASIC]
        age = allx.copy()
        age["pack_years"] = age.pack_years.fillna(age.pack_years.median())
        slopes = score.decline(vals, age, y[ix], keys).rename(
            columns={"training": "adjustment"}
        )
        assoc.append(slopes.assign(group=label).drop(columns=["scope", "size"]))
        times = ft.block_scan(src, folder, 37147, data.index[ix])
        day = times.day.to_numpy()
        groups = {
            "person": np.arange(len(ix)),
            "day": day,
            "month": times.month.to_numpy(),
            "third": ft.thirds(day),
        }
        x = allx.to_numpy(float)
        for label2, g in groups.items():
            if len(set(g)) < 2:
                raise ValueError("Single group")
            base = ft.prediction(x, y[ix], g)
            for i, (a, k, _) in enumerate(keys):
                p = ft.prediction(np.column_stack([x, vals[:, i]]), y[ix], g)
                future.append(
                    fc.record(
                        p,
                        y[ix],
                        base,
                        group=label,
                        block=label2,
                        adjustment=a,
                        method=k,
                        compare_mae=np.mean(abs(y[ix] - base)),
                        compare_mse=np.mean((y[ix] - base) ** 2),
                    )
                )
    t = pd.DataFrame(future)
    ref = read(fd.OUT / "scan_errors.csv")
    for r in t.query("group==@f.FIRST and adjustment==@ORIG").itertuples():
        if r.method not in ft.METHODS:
            continue
        s = ref[(ref.block == r.block) & (ref.method == r.method) & ~ref.time]
        for v in ("mae", "mse"):
            np.testing.assert_allclose(getattr(r, v), s[v].item(), atol=1e-8)
    return pd.concat(assoc, ignore_index=True), t


def therapy(genes, axes, trials):
    earlier = read(fd.OUT / "inhalers.csv")
    rows = []
    for trial, q in trials.items():
        val, boots, omit = fd.trial.contrast(q, genes, axes)
        lo, hi = np.quantile(boots, [0.025, 0.975], axis=0)
        for i, (a, k, _) in enumerate(axes):
            if a == ORIG:
                old = earlier[
                    (earlier.scope == fd.EXTERNAL)
                    & (earlier.training == fd.FORMER)
                    & (earlier["size"] == "all")
                    & (earlier.method == k)
                    & (earlier.arm == q.key)
                    & (earlier.subset == q.subset)
                ]
                np.testing.assert_allclose(val[i], old.cosine.item(), atol=1e-10)
            rows.append(
                {
                    "adjustment": a,
                    "method": k,
                    "arm": q.key,
                    "subset": q.subset,
                    "active": q.n1,
                    "control": q.n0,
                    "primary": trial in (fd.trial.FLU, fd.trial.BUD),
                    "cosine": val[i],
                    "lower": lo[i],
                    "upper": hi[i],
                    "omit_min": omit[:, i].min(),
                    "omit_max": omit[:, i].max(),
                }
            )
    return pd.DataFrame(rows)


def rules(assoc, errors, drugs):
    out = []
    for label in ADJ:
        z = assoc[
            (assoc.group == f.FIRST)
            & (assoc.adjustment == label)
            & assoc.method.isin(fd.RUNS)
        ]
        j = errors[(errors.group == f.FIRST) & (errors.adjustment == label)]
        primary = j[j.method == fd.MODEL].set_index("block", verify_integrity=True)
        rank = j[j.method.isin(fd.BASES)].groupby("block")[["mae", "mse"]].min()
        t = drugs[
            (drugs.adjustment == label) & (drugs.method == fd.MODEL) & drugs.primary
        ]
        if len(t) != 2 or len(z) != 2 or len(primary) != 4 or len(rank) != 4:
            raise ValueError("Partial tests")
        good = z.loss_ml_per_year_per_sd.gt(0).all()
        clinical = (primary.mae < primary.compare_mae).all() and (
            primary.mse < primary.compare_mse
        ).all()
        lab = t.lower.gt(0).all()
        measured = (primary[["mae", "mse"]] < rank.reindex(primary.index)).all().all()
        ok = good and clinical and lab
        out.append(
            {
                "adjustment": label,
                "primary": label == MAIN,
                "both_seeds": good,
                "all_splits": clinical,
                "both_inhalers": lab,
                "beats_measured": measured,
                "passes": ok,
                "prefer_model": ok and measured,
            }
        )
    return pd.DataFrame(out)


def run(src, disarm, folder, check):
    rows = matched(fd.a.rep.small_former(src)[0])
    _, c, y, _, _, ranks, _ = f.inputs(src, disarm)
    genes, old, trials = fd.frozen(src, disarm)
    axes = weights(genes, old[fd.EXTERNAL])
    risk = ranks @ np.stack(list(axes.values())).T
    assoc, errors = held(c, risk, y, axes, src, folder)
    print("Scored", len(errors), "forecasts", flush=True)
    smoke = smoking(src, genes, axes)
    drugs = therapy(genes, axes, trials)
    decision = rules(assoc, errors, drugs)
    for key, table in [
        ("overlap", rows),
        ("loss", assoc),
        ("errors", errors),
        ("exposure", smoke),
        ("trials", drugs),
        ("diagnostic", decision),
    ]:
        fa.a.cd.publish(fa.ROOT / (key + ".csv"), table, check)
    print(decision.to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("src", type=Path)
    p.add_argument("disarm", type=Path)
    p.add_argument("folder", type=Path)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    run(a.src, a.disarm, a.folder, a.check)

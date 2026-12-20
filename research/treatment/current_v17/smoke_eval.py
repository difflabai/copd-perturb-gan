"""Cross-study direction tests. Resample people. Never pool cultures, studies, days or seeds."""

import argparse
import itertools
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

import airway_direction as ad
import airway_response as ar
import smoke_fit as fit
from smoke_data import DAYS, GROUP, PEOPLE, P
from three_base import HERE, save

SIZES = ("half", "all")
ARMS = [ad.RAW, ad.MAP, ad.PG, "seed_22", "seed_251"]
METHODS = list(ad.METHODS)
PANELS = ["Common", "Full"]
BASAL = HERE.parent / "basal"


def panels(bank, *others):
    common = ad.a.read("symbols.csv")
    genes = pd.Index(bank[0])
    for q in others:
        genes = genes.intersection(q, sort=False)
    primary = genes.intersection(common.gene[common.primary], sort=False)
    if len(primary) < 500 or not genes.is_unique:
        raise ValueError("Insufficient overlap")
    return [(PANELS[0], primary), (PANELS[1], genes)]


def mean_flip(v):
    if v.shape != (3,) or not np.isfinite(v).all():
        raise ValueError("Require one value per donor")
    w = np.array(list(itertools.product([-1, 1], repeat=3)))
    return float((abs(w @ v) >= abs(v.sum()) - 1e-12).mean())


def smoke_axes(d, genes, p=None):
    rows = {}
    for g in GROUP:
        a = d[d.group.eq(g)]
        sel = [p] if p is not None else PEOPLE
        scores = [
            a[a.held.eq(k)]
            .set_index("GeneName", verify_integrity=True)
            .loc[genes, METHODS]
            for k in sel
        ]
        for name in METHODS:
            v = np.stack([s[name].to_numpy(float) for s in scores])
            rows[g, name] = ad.combine(v) if len(v) > 1 else ad.unit(v[0])
    return rows


def observations(a, x):
    q = x.to_numpy().T
    meta = a.loc[a.exposed.eq(1)].reset_index(drop=True)
    if not np.array_equal(a.exposed, [0, 1] * 27) or not np.array_equal(
        x.columns, a.column
    ):
        raise ValueError("Pair order")
    diff = pd.DataFrame(q[::2] - q[1::2], columns=x.index)
    mean = diff.groupby([meta.person, meta.day]).mean()
    if mean.shape != (9, len(x)):
        raise ValueError("Wrong sample count")
    return mean


def cross(a, x, d, bank):
    diff = observations(a, x)
    results = []
    for label, genes in panels(bank, x.index):
        diag = {
            (size, sm, method): ad.decode(bank, method, size, genes, sm)
            for size in SIZES
            for sm in ad.SETS
            for method in METHODS
        }
        for p in PEOPLE:
            own = smoke_axes(d, genes, p)
            for day in DAYS:
                t = ad.unit(diff.loc[(p, day), genes].to_numpy(float))
                header = {"person": p, "day": day, "panel": label, "genes": len(genes)}
                for (size, sm, method), ax in diag.items():
                    results.append(
                        dict(
                            **header,
                            training="COPD",
                            size=size,
                            people=sm,
                            method=method,
                            cosine=t @ ax,
                        )
                    )
                for (g, method), ax in own.items():
                    results.append(
                        dict(
                            **header,
                            training="Exposure",
                            size=g,
                            people="both",
                            method=method,
                            cosine=t @ ax,
                        )
                    )
    v = pd.DataFrame(results)
    summary = []
    groups = ["training", "size", "people", "panel", "day", "method"]
    for key, h in v.groupby(groups):
        z = (
            h.set_index("person", verify_integrity=True)
            .loc[list(PEOPLE), "cosine"]
            .to_numpy()
        )
        summary.append(
            dict(
                **dict(zip(groups, key, strict=True)),
                genes=h.genes.iloc[0],
                average=z.mean(),
                positive=(z > 0).sum(),
                adults=(z[0] + z[2]) / 2,
                smallest=z.min(),
                largest=z.max(),
                two_sided=mean_flip(z),
            )
        )
    s = pd.DataFrame(summary)
    decision = {}
    for tag in ["COPD", "Exposure"]:
        w = s[
            s.training.eq(tag)
            & s["size"].eq("all")
            & s.people.eq("both")
            & s.day.eq(21)
        ]
        main = w[w.panel.eq("Common")].set_index("method")
        full = w[w.panel.eq("Full")].set_index("method")
        z = main.loc[ad.PG]
        decision[tag] = bool(
            z.positive == 3
            and main.average[["seed_22", "seed_251"]].min() > 0
            and z.average > main.average[[ad.RAW, ad.MAP]].max()
            and full.average[ad.PG] > 0
        )
    return v, s, decision


def contrast(x, weights, boot, leave, axes):
    v = np.asarray(x, dtype=float)
    v = v - v.mean(1, keepdims=True)
    if not np.isfinite(v).all() or not np.allclose(np.linalg.norm(axes, axis=0), 1):
        raise ValueError("Inputs")
    q = v @ axes
    gram = v @ v.T

    def weighted(draw):
        norm = np.sqrt(((draw @ gram) * draw).sum(1))
        if not np.isfinite(norm).all() or norm.min() < 1.0e-12:
            raise ValueError("Invalid comparison")
        return (draw @ q) / norm[:, None]

    return (
        weighted(weights[None, :])[0],
        weighted(boot) if boot is not None else None,
        weighted(leave),
    )


def both(bank, d, genes):
    raw = smoke_axes(d, genes)
    values = {("Exposure", g, "both", n): a for (g, n), a in raw.items()}
    for size in SIZES:
        for label in ad.SETS:
            for method in ARMS:
                values["COPD", size, label, method] = ad.decode(
                    bank, method, size, genes, label
                )
    return values


def trials(d, bank, src, az, disarm):
    out = []
    for trial, allocation, meta in ar.trial_stream(src, az, disarm):
        w, leave, boot, _perm = trial.draws
        for panel, genes in panels(bank, d.GeneName.unique(), trial.data.columns):
            values = both(bank, d, genes)
            A = np.stack(list(values.values()), axis=1)
            delta, b, drop = contrast(trial.data[genes], w, boot, leave, A)
            names = list(values)
            if b is not None:
                lo, hi = np.quantile(b, [0.025, 0.975], axis=0)
            else:
                lo, hi = np.full((2, len(values)), np.nan)
            for j, (tag, size, status, method) in enumerate(names):
                raw = names.index((tag, size, status, ad.RAW))
                alternative = names.index(("COPD", "all", "both", ad.PG))
                if b is not None:
                    effect = np.quantile(b[:, j] - b[:, raw], [0.025, 0.975])
                    compare = np.quantile(b[:, j] - b[:, alternative], [0.025, 0.975])
                else:
                    effect = compare = [np.nan, np.nan]
                out.append(
                    {
                        "study": trial.series,
                        "key": trial.key,
                        "subset": trial.subset,
                        "treated": trial.n1,
                        "reference": trial.n0,
                        "training": tag,
                        "size": size,
                        "people": status,
                        "method": method,
                        "panel": panel,
                        "genes": len(genes),
                        "score": delta[j],
                        "low": lo[j],
                        "high": hi[j],
                        "leave_min": drop[:, j].min(),
                        "leave_max": drop[:, j].max(),
                        "over_raw": delta[j] - delta[raw],
                        "gain_low": effect[0],
                        "gain_high": effect[1],
                        "over_disease": delta[j] - delta[alternative],
                        "difference_low": compare[0],
                        "difference_high": compare[1],
                        "draws": len(b) if b is not None else 0,
                    }
                )
        print(trial.key, trial.subset, flush=True)
    return pd.DataFrame(out)


def culture(src, d, bank):
    with patch.object(sys, "path", [str(BASAL), *sys.path]):
        import evaluate

        if Path(evaluate.__file__).resolve() != BASAL / "evaluate.py":
            raise ImportError("Wrong cohort")
        _, old, v, q, same, _ = evaluate.experiment(src)
    if (
        same.sum() != 7
        or not q.columns.equals(v.columns)
        or not old.columns.equals(v.columns)
    ):
        raise ValueError("Different donors")
    out = []
    for panel, genes in panels(bank, d.GeneName.unique(), q.index):
        values = both(bank, d, genes)
        for comparison, x in [
            ("Quercetin", q - v),
            ("Processing", (v - old).loc[:, same]),
        ]:
            scores = ad.unit(x.loc[genes].T.to_numpy()) @ np.stack(
                list(values.values()), axis=1
            )
            for j, (tag, size, status, method) in enumerate(values):
                for i, z in enumerate(scores[:, j]):
                    out.append(
                        {
                            "sample": x.columns[i],
                            "comparison": comparison,
                            "training": tag,
                            "size": size,
                            "people": status,
                            "method": method,
                            "panel": panel,
                            "genes": len(genes),
                            "cosine": z,
                        }
                    )
    v = pd.DataFrame(out)
    summary = v.groupby(
        ["comparison", "training", "size", "people", "method", "panel", "genes"],
        as_index=False,
    ).agg(
        n=("cosine", "size"),
        average=("cosine", "mean"),
        positive=("cosine", lambda q: (q > 0).sum()),
    )
    return v, summary


def run(src, az, disarm, check):
    a, x, d = fit.frozen()
    bank = ad.read()
    pairs, s, decision = cross(a, x, d, bank)
    t = trials(d, bank, src, az, disarm)
    c, e = culture(src, d, bank)
    for k, v in [
        ("donors.csv", pairs),
        ("comparisons.csv", s),
        ("trials.csv.gz", t),
        ("quercetin.csv", c),
        ("control.csv", e),
        ("decision.json", decision),
    ]:
        save(P / k, v, check)
    print(decision, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for key in ["src", "az", "disarm"]:
        p.add_argument(key, type=Path)
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))

"""Apply frozen airway contrasts to separate treated cohorts and follow-up slopes."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t as t_dist

import airway_data as a
import airway_direction as ad
import airway_trial as az
import treated_score as ts

FREEZE = "ecf6871de1caa3ad75b18f5a72c9ecc12ece9284"
PRIMARY = (ad.PG, "all", "both")
OLD = "basal", "basal_model"
EXTRA = ("lung_mean", "lung_compressed", "lung_model")
REPEAT = "fluticasone_6mo"
PLUS = "with_lung"
FAMILIES = (ad.RAW, ad.MAP, ad.EVERYONE)


def panels(bank, x, ref, lung):
    symbols = a.read("symbols.csv")
    eligible = pd.Index(bank[0]).intersection(x.columns, sort=False)
    primary = eligible.intersection(symbols.loc[symbols.primary, "gene"], sort=False)
    if len(primary) < 600 or len(eligible) < 5000:
        raise ValueError("Insufficient trial coverage")
    if not np.isfinite(ref.loc[primary].to_numpy(float)).all():
        raise ValueError("Incomplete primary comparison")
    common = primary.intersection(lung.index, sort=False)
    if len(common) < 500:
        raise ValueError("Short common panel")
    return [(a.PANEL, primary), (PLUS, common), (a.LARGE, eligible)]


def groups(bank, genes, panel, ref, lung):
    # A column holds an unscaled per-group difference until the recipient gene list is known.
    j = pd.Index(bank[0]).get_indexer(genes)
    if min(j) < 0 or not genes.is_unique:
        raise ValueError("Bad gene order")
    out = {}
    for (method, size), d in bank[1].items():
        for smoke in ad.SETS:
            out[method, size, smoke] = d[ad.sources(smoke=smoke)][:, j]
    if panel != a.LARGE:
        old = ref.loc[genes]
        for m, key in zip(OLD, ["direct", "separate"], strict=True):
            out[m, "original", "none"] = -old[[key]].to_numpy(float).T
        np.testing.assert_allclose(
            ad.combine(out[ad.EVERYONE, "all", "both"]),
            ad.combine(-old[list(a.GROUPS)].to_numpy(float).T),
            atol=1e-10,
        )
    if panel == PLUS:
        for m, key in zip(EXTRA, ts.SOURCES, strict=True):
            out[m, "original", "none"] = -lung.loc[genes, [key]].to_numpy(float).T
    return out


def drop_gene(y, groups):
    """Recenter and renormalize each stratum and their mean after EACH deletion."""
    u = ad.unit(groups)
    p = len(y)
    r = p / (p - 1)
    y = y - y.mean()
    # Dot products of mean-centered vectors after deleting j equal the original
    # dot product minus p/(p-1) times the product of the centered j entries.
    inv = 1 / np.sqrt(1 - r * u**2)
    y2 = y @ y - r * y**2
    top = ((u @ y)[:, None] - r * u * y) * inv
    length = (inv * ((u @ u.T) @ inv)).sum(0) - r * ((u * inv).sum(0)) ** 2
    d = top.sum(0) / np.sqrt(y2 * length)
    if not np.isfinite(d).all():
        raise ValueError("Zero variance after removal")
    return d


def study_estimate(q, allocation, bank, ref, lung):
    w, leave, boot, perm = q.draws
    for panel, genes in panels(bank, q.data, ref, lung):
        title = {
            "study": q.series,
            "key": q.key,
            "subset": q.subset,
            "treated": q.n1,
            "reference": q.n0,
            "panel": panel,
            "genes": len(genes),
        }
        comps = groups(bank, genes, panel, ref, lung)
        rules = list(comps)
        axes = np.stack([ad.combine(f) for f in comps.values()], axis=1)
        x = q.data[genes].to_numpy(float)
        if not np.isfinite(x).all():
            raise ValueError("Invalid matrix")
        x = x - x.mean(1, keepdims=True)
        proj = x @ axes
        v = w @ x
        p = w @ proj
        cosine = p / np.linalg.norm(v)
        gram = x @ x.T

        def selected(draw, gram=gram, proj=proj):
            length = np.sqrt(((draw @ gram) * draw).sum(1))
            if length.min() <= 1e-12:
                raise ValueError("Zero norm")
            return (draw @ proj) / length[:, None]

        remove = selected(leave)
        count, total = None, None
        if allocation is not None:
            count, total = az.exact(proj, *allocation)
        elif perm is not None:
            count = (abs(perm @ proj) >= abs(p) - 1e-13).sum(0) + 1
            total = len(perm) + 1
        resample = None if boot is None else selected(boot)
        lo, hi = (
            (np.repeat(np.nan, len(axes.T)),) * 2
            if boot is None
            else np.quantile(resample, [0.025, 0.975], axis=0)
        )
        rows = []
        for i, (rule, u) in enumerate(comps.items()):
            delete = drop_gene(v, u)
            rows.append(
                dict(
                    **title,
                    method=rule[0],
                    size=rule[1],
                    smoking=rule[2],
                    projection=p[i],
                    score=cosine[i],
                    low=lo[i],
                    high=hi[i],
                    exact=allocation is not None,
                    hits=None if count is None else int(count[i]),
                    draws=total,
                    p=np.nan if count is None else count[i] / total,
                    person_min=remove[:, i].min(),
                    person_max=remove[:, i].max(),
                    gene_min=delete.min(),
                    gene_max=delete.max(),
                    min_without=genes[delete.argmin()],
                    max_without=genes[delete.argmax()],
                )
            )
        gains = []
        i = rules.index(PRIMARY)
        for j, (method, size, smoke) in enumerate(rules):
            if j == i:
                continue
            lower, upper = (
                (np.nan, np.nan)
                if resample is None
                else np.quantile(resample[:, i] - resample[:, j], [0.025, 0.975])
            )
            gains.append(
                dict(
                    **title,
                    over=method,
                    size=size,
                    smoking=smoke,
                    paired_gain=cosine[i] - cosine[j],
                    low=lower,
                    high=upper,
                )
            )
        yield rows, gains


def trial_stream(src, azdir, disarm):
    for q, alloc, audit in az.cases(azdir, disarm / "hgnc_complete_set.txt"):
        yield q, alloc, audit
    for method, where in [(ts.randomized, disarm), (ts.treatment, src)]:
        for q in method(where):
            if q.main:
                yield q, None, None


def regression(x, c, y, include):
    """Adjusted slope and HC3 robust residual-t interval per sample SD."""
    x = (x - x.mean()) / x.std(ddof=1)
    cols = ["age", "male", "current", "pack_years", "fev1_pct"] + (
        ["copd"] if include else []
    )
    design = c[cols].astype(float).copy()
    missing = design.pack_years.isna()
    design.loc[missing, "pack_years"] = design.pack_years.median()
    X = np.column_stack([np.ones(len(y)), x, design.to_numpy()])
    if (
        not np.isfinite(X).all()
        or not np.isfinite(y).all()
        or np.linalg.matrix_rank(X) != X.shape[1]
    ):
        raise ValueError("Invalid covariates")
    proj = np.linalg.solve(X.T @ X, X.T)
    beta = proj @ y
    err = y - X @ beta
    leverage = (proj.T * X).sum(1)
    se = np.linalg.norm(proj[1] * err / (1 - leverage))
    df = len(X) - X.shape[1]
    half = t_dist.ppf(0.975, df) * se
    return {
        "n": len(x),
        "imputed": int(missing.sum()),
        "slope": beta[1],
        "se": se,
        "low": beta[1] - half,
        "high": beta[1] + half,
        "p": 2 * t_dist.sf(abs(beta[1] / se), df),
    }


def followup(bank, src):
    x, c, y, *_ = a.source.pp.load(src)
    meta, baseline = a.rep.same_study(src)[0]
    np.testing.assert_array_equal(x.to_numpy(), baseline[x.columns].to_numpy())
    np.testing.assert_allclose(
        c[meta.columns].to_numpy(float), meta.to_numpy(float), equal_nan=True
    )
    if len(y) != 134 or c.copd.sum() != 49 or ad.sources(a.FIRST) != [4, 5]:
        raise ValueError("Wrong participant set")
    tab = a.read("symbols.csv")
    out = []
    for panel, genes in [(a.PANEL, tab.loc[tab.primary, "gene"]), (a.LARGE, tab.gene)]:
        data = x[genes].to_numpy()
        for m, size in ad.PREDICTORS:
            for s in ad.SETS:
                u = ad.decode(bank, m, size, genes, s, exclude=a.FIRST)
                risk = -data @ u
                for include in (False, True):
                    keep = np.ones(len(c), bool) if include else c.copd.eq(1).to_numpy()
                    out.append(
                        dict(
                            sample="everyone" if include else "copd",
                            method=m,
                            size=size,
                            smoking=s,
                            panel=panel,
                            genes=len(genes),
                            **regression(risk[keep], c[keep], -y[keep], include),
                        )
                    )
    return pd.DataFrame(out)


def assess(data, gains):
    base = data[(data.panel == a.PANEL) & (data["size"] == "all")]
    test = base[(base.key == "Sputum") & (base.subset == az.UNADJ)]
    both = base[(base.method == ad.PG) & (base.smoking == "both")]

    def one(series):
        if len(series) != 1 or not np.isfinite(series.iloc[0]):
            raise ValueError("Missing decision field")
        return float(series.iloc[0])

    p = test[(test.method == ad.PG) & (test.smoking == "both")]
    if not p.exact.all() or one(p.draws) != 2496144:
        raise ValueError("Wrong reference")

    def positive(method, smoke):
        return one(test[(test.method == method) & (test.smoking == smoke)].score) > 0

    gain = gains[
        (gains.key == "Sputum")
        & (gains.subset == az.UNADJ)
        & (gains.panel == a.PANEL)
        & (gains["size"] == "all")
        & (gains.smoking == "both")
    ]
    tests = {
        "primary": one(p.projection) > 0 and one(p.p) < 0.05,
        "adjusted": one(both[(both.key == "Sputum") & (both.subset == az.ADJ)].score)
        > 0,
        "seeds": all(positive(f"seed_{s}", "both") for s in a.SEEDS),
        "smoking": all(positive(ad.PG, s) for s in ["current", "former"]),
        "omit_person": one(p.person_min) > 0,
        "omit_gene": one(p.gene_min) > 0,
        "disarm": one(both[both.key == ts.PRIMARY].score) > 0,
        "glucold": one(both[both.key == REPEAT].score) > 0,
        "over_direct": one(gain[gain.over == ad.RAW].low) > 0,
        "over_compressed": one(gain[gain.over == ad.MAP].low) > 0,
    }
    return {"freeze": FREEZE, "decisions": tests, "advance": all(tests.values())}


def run(src, azdir, disarm, check):
    bank = ad.read()
    lung, _ = ts.axes()
    ref = a.cd.read(a.ROOT / "repurpose/contrasts.csv.gz").set_index(
        "gene", verify_integrity=True
    )
    out = []
    gains = []
    info = None
    for q, alloc, audit in trial_stream(src, azdir, disarm):
        if audit:
            info = audit
        for rows, paired in study_estimate(q, alloc, bank, ref, lung):
            out.extend(rows)
            gains.extend(paired)
        print(q.key, q.subset, len(out), flush=True)
    data = pd.DataFrame(out)
    diffs = pd.DataFrame(gains)
    # Independently recompute the previously published smoking-matched score.
    saved = a.cd.read(a.ROOT / "tissue_check/trial.csv")
    for key in (ts.PRIMARY, "SAL/FLU"):
        r = data[
            (data.key == key)
            & (data.panel == a.PANEL)
            & (data.smoking == "both")
            & (data.method == ad.EVERYONE)
        ]
        old = saved[
            (saved.group == key)
            & (saved.scale == "original")
            & (saved.subset == "stratified")
            & (saved["view"] == "six smoking comparisons")
        ]
        if len(r) != 1 or len(old) != 1:
            raise ValueError("Missing original comparison")
        np.testing.assert_allclose(
            r[["score", "low", "high", "p"]].to_numpy(float),
            old[["cosine", "low", "high", "p"]].to_numpy(float),
            atol=1e-9,
        )
    if (
        data.duplicated(["key", "subset", "panel", "method", "size", "smoking"]).any()
        or data.key.nunique() != 12
    ):
        raise ValueError("Endpoint count")
    result = assess(data, diffs)
    result["trial"] = info
    a.save("treatment.csv.gz", data, check)
    a.save("paired.csv.gz", diffs, check)
    a.save("decline.csv", followup(bank, src), check)
    a.save("decision.json", result, check)
    print("Advance", result["advance"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for folder in ("src", "azdir", "disarm"):
        p.add_argument(folder, type=Path)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    run(args.src, args.azdir, args.disarm, args.check)

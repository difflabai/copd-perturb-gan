"""Separate COPD discrimination, measured walking and the incremental value of RNA."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score

import blood_axes as ba
import blood_data as bd
import blood_fit as bf
import blood_subsets as bs
import blood_validate as v

TRAIN = bd.TRAIN[0]
B = bd.B
BASIC = ["age_enroll", "gender", "ats_packyears", "bmi"]
FEV = "fev1pp_utah"
WALK = "distwalked"


def clinical(g, folder, views):
    data, meta = v.read(g, folder, bd.EVAL)
    z = meta[["smokcignow", "finalgold", *BASIC, FEV, WALK]].apply(
        pd.to_numeric, errors="coerce"
    )
    mask = z.smokcignow.eq(0) & z.finalgold.between(0, 4)
    z = z.loc[mask]
    if len(z) != 95 or z.isna().any().any():
        raise ValueError("Missing covariates")
    result = pd.DataFrame(
        data.loc[mask].values @ ba.unit(views.loc[data.columns].to_numpy().T).T,
        columns=views.columns,
        index=z.index,
    )
    return result, z


def diagnosis(scores, meta):
    rows = []
    for key, case in [
        ("all", meta.finalgold.ge(1)),
        ("grades_2_4", meta.finalgold.ge(2)),
        ("grade_1", meta.finalgold.eq(1)),
    ]:
        keep = case | meta.finalgold.eq(0)
        y = case[keep].to_numpy(int)
        t = scores[keep].to_numpy()
        estimate = v.discrimination(t, y, np.arange(len(t)), True)
        b = v.interval(t, y, y, True)
        for j, method in enumerate(scores):
            lo, hi = np.quantile(b[j], [0.025, 0.975])
            np.testing.assert_allclose(roc_auc_score(y, t[:, j]), estimate[j])
            rows.append(
                {
                    "group": key,
                    "method": method,
                    "controls": len(y) - int(y.sum()),
                    "cases": int(y.sum()),
                    "auc": estimate[j],
                    "low": lo,
                    "high": hi,
                }
            )
    return pd.DataFrame(rows)


def assoc(scores, z):
    rows = []
    for key, target, keep in [
        ("FEV1", FEV, z.finalgold.gt(0)),
        ("distance", WALK, z.finalgold.gt(0)),
        ("positive", WALK, z.finalgold.gt(0) & z[WALK].gt(0)),
    ]:
        y = -z.loc[keep, target].to_numpy()
        x = scores.loc[keep].to_numpy()
        basic = z.loc[keep, BASIC].to_numpy()
        strata = z.loc[keep, "gender"].to_numpy()
        options = {"none": np.ones((len(y), 1)), "basic": basic}
        if target == WALK:
            options["basic_and_FEV1"] = z.loc[keep, BASIC + [FEV]].to_numpy()
        for tag, c in options.items():
            est = v.partial(x, y, c)
            draws = v.draws(strata)
            vals = np.stack([v.partial(x[j], y[j], c[j]) for j in draws])
            if not np.isfinite(vals).all():
                raise ValueError("Invalid resampling")
            for j, name in enumerate(scores):
                lo, hi = np.quantile(vals[:, j], [0.025, 0.975])
                if tag == "none":
                    np.testing.assert_allclose(est[j], spearmanr(x[:, j], y).statistic)
                rows.append(
                    {
                        "outcome": key,
                        "adjustment": tag,
                        "method": name,
                        "people": len(y),
                        "r": est[j],
                        "low": lo,
                        "high": hi,
                    }
                )
    return pd.DataFrame(rows)


def forecast(z, y):
    design = np.column_stack([np.ones(len(y)), z])
    # Exact OLS case-deletion residuals. No slope or intercept is estimated on a held-out person.
    q, _ = np.linalg.qr(design, mode="reduced")
    if np.linalg.matrix_rank(design) != q.shape[1]:
        raise ValueError("Singular regression")
    h = np.sum(q * q, axis=1)
    if np.any(h > 1.0 - 1.0e-10):
        raise ValueError("Singular held-out fit")
    err = (y - q @ (q.T @ y)) / (1.0 - h)
    for i in range(min(3, len(y))):
        j = np.arange(len(y)) != i
        beta = np.linalg.lstsq(design[j], y[j], rcond=None)[0]
        np.testing.assert_allclose(err[i], y[i] - design[i] @ beta, atol=1e-7)
    return err


def comparisons(scores, z):
    rows = []
    for scope, keep in [
        ("all", z.finalgold.gt(0)),
        ("positive", z.finalgold.gt(0) & z[WALK].gt(0)),
    ]:
        cov = z.loc[keep, BASIC + [FEV]].to_numpy()
        cols = {"mean": cov[:, :0], "clinical": cov}
        for name in scores:
            cols[name] = np.column_stack([cov, scores.loc[keep, name]])
        raw = z.loc[keep, WALK].to_numpy()
        for scale, y in [("distance", raw), ("log1p", np.log1p(raw))]:
            for k in range(-1, len(y)):
                use = np.arange(len(y)) != k
                for name, x in cols.items():
                    err = forecast(x[use], y[use])
                    rows.append(
                        {
                            "group": scope,
                            "scale": scale,
                            "drop": k,
                            "method": name,
                            "n": len(err),
                            "mae": np.abs(err).mean(),
                            "rmse": np.sqrt(np.mean(err**2)),
                        }
                    )
    t = pd.DataFrame(rows)
    for baseline in ["mean", "clinical"]:
        a = t[t.method == baseline].set_index(["group", "scale", "drop"])[
            ["mae", "rmse"]
        ]
        t = t.join(
            a.add_prefix(baseline + "_"), on=["group", "scale", "drop"], validate="m:1"
        )
        for k in ["mae", "rmse"]:
            t[f"gain_{baseline}_{k}"] = t[baseline + "_" + k] - t[k]
    results = []
    for (group, scale, method), tests in t.groupby(["group", "scale", "method"]):
        a = tests[tests["drop"] == -1].iloc[0]
        other = tests[tests["drop"] != -1]
        r = {
            "group": group,
            "scale": scale,
            "method": method,
            "n": a.n,
            "mae": a.mae,
            "rmse": a.rmse,
        }
        wins = []
        for key in [k for k in a.index if k.startswith("gain_")]:
            r[key] = a[key]
            r[key + "_min"] = other[key].min()
            r[key + "_max"] = other[key].max()
            wins.append(a[key] > 0)
        r["wins"] = all(wins)
        results.append(r)
    out = pd.DataFrame(results)
    out["all_checks"] = out.groupby("method").wins.transform("all")
    return out


def nuisance(g, folder):
    meta = bd.metadata(g, TRAIN)
    x, y, genes = bd.load_training(folder, TRAIN)
    m = meta.loc[bd.training(TRAIN, meta).index]
    comp = m[[k for k in m if "10^9/l" in k]].apply(pd.to_numeric, errors="coerce")
    if comp.shape[1] != 5:
        raise ValueError("Missing cell categories")
    fractions = comp.div(comp.sum(axis=1, min_count=5), axis=0)
    rows = []
    for fold, size, tr, te in bf.subsets(y, TRAIN):
        if size != "full":
            continue
        directions, _ = ba.outputs(TRAIN, x, y, genes, fold, size, tr, te)
        for name in ["generated", "direct", "projected"]:
            score = x[te] @ ba.unit(directions[name])
            for label, use in [("all", np.ones(len(te), bool)), ("COPD", y[te] == 1)]:
                ix = te[use]
                q = score[use]
                batch = m["microarray batch"].iloc[ix].values
                avg = np.asarray([q[batch == k].mean() for k in batch])
                r2 = 1 - ((q - avg) ** 2).sum() / ((q - q.mean()) ** 2).sum()
                rows.append(
                    {
                        "fold": fold,
                        "method": name,
                        "group": label,
                        "metric": "variance_fraction",
                        "variable": "batch",
                        "n": len(q),
                        "value": r2,
                    }
                )
                for k in fractions:
                    f = fractions[k].iloc[ix]
                    ok = np.isfinite(f.values)
                    rows.append(
                        {
                            "fold": fold,
                            "method": name,
                            "group": label,
                            "metric": "spearman",
                            "variable": k.split()[0],
                            "n": ok.sum(),
                            "value": spearmanr(q[ok], f.values[ok]).statistic,
                        }
                    )
    return pd.DataFrame(rows)


def run(g, folder, check):
    bf.eligible()
    axes = ba.frozen()
    bs.publish(g, folder, True)
    sub = bd.cd.read(bs.EX / "axes.csv.gz").set_index("gene")
    names = [f"{TRAIN}_full_{k}" for k in ba.COMMON] + ["tissue_generated"]
    more = [k for k in sub if k.endswith(("_generated", "_direct", "_projected"))]
    scores, z = clinical(g, folder, axes[names].join(sub[more], validate="1:1"))
    for file, fun in [
        ("severity", diagnosis),
        ("function", assoc),
        ("walk", comparisons),
    ]:
        table = fun(scores, z)
        bd.publish(file + ".csv", table, check)
        print(file, table.shape, flush=True)
    bd.publish("mixture.csv", nuisance(g, folder), check)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("raw", type=Path)
    p.add_argument("folder", type=Path)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    run(a.raw, a.folder, a.check)

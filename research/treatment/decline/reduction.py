"""Replay every selection and shrinkage choice on null labels. Keep only aggregates."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold

from nested import (
    CLINICAL,
    PENALTIES,
    PRIMARY,
    REPEATS,
    SEED,
    choose,
    design,
    grid,
    nested,
    permuted,
    scale,
)
from participants import HERE, load, publish
from prognosis import paired

TOP = "top100"


def compute(x, c, Y, train, test, outer=False):
    ix = np.r_[train, test]
    n = len(train)
    a = design(c[ix], n)
    pinv = np.linalg.pinv(a[:n])
    fitted = a @ (pinv @ Y[train])
    r = Y[train] - fitted[:n]
    z = x[ix]
    v, rms, keep = scale(z - a @ (pinv @ z[:n]), n)
    corr = np.abs(r.T @ v[:n])
    selections = np.argpartition(-corr, 99, axis=1)[:, :100]
    predictions = np.empty((len(test), len(PENALTIES), Y.shape[1]))
    weights = None
    for k, idx in enumerate(selections):
        # Match stable sorting for observed labels and any boundary ties.
        if k == 0 or np.sum(corr[k] >= corr[k, idx].min()) > 100:
            idx = np.argsort(-corr[k], kind="stable")[:100]
        selected = v[:, idx]
        out, b = grid(selected, r[:, [k]], n, weights=k == 0 and outer)
        predictions[:, :, k] = out[:, :, 0] + fitted[n:, k, None]
        if k == 0 and outer:
            loc = np.flatnonzero(keep)[idx]
            coef = np.zeros((x.shape[1], len(PENALTIES)))
            coef[loc] = b / rms[loc, None]
            weights = (loc, coef)
    return predictions, weights, fitted[n:]


def selected(x, c, Y, tr, te, strata, seed, parts=4):
    inner = StratifiedKFold(parts, shuffle=True, random_state=seed)
    losses = np.zeros((len(PENALTIES), Y.shape[1]))
    for a, b in inner.split(tr, strata[tr]):
        preds, _, _ = compute(x, c, Y, tr[a], tr[b])
        losses += np.square(preds - Y[tr[b], None, :]).sum(axis=0)
    idx = choose(losses)
    forecasts, (genes, beta), clinical = compute(x, c, Y, tr, te, True)
    return (
        forecasts[:, idx, np.arange(Y.shape[1])],
        clinical,
        genes,
        beta[:, idx[0]],
        idx,
    )


def stability(picks, coef, genes):
    mask = np.zeros_like(coef)
    mask[np.arange(len(picks))[:, None], picks] = 1.0
    assert np.all(mask.sum(axis=1) == 100) and np.all(coef[~mask.astype(bool)] == 0)
    counts = mask.sum(axis=0).astype(int)
    common = pd.DataFrame(
        {
            "gene": genes,
            "selected": counts,
            "positive": (coef > 0).sum(axis=0),
            "negative": (coef < 0).sum(axis=0),
            "mean_weight": coef.mean(axis=0),
        }
    )
    common = common.loc[common.selected > 0].sort_values(
        ["selected", "gene"], ascending=[False, True]
    )
    overlap = mask @ mask.T
    stats = []
    for kind, ids in [
        ("all", np.ones_like(overlap, bool)),
        (
            "same_repeat",
            np.equal.outer(np.arange(len(mask)) // 5, np.arange(len(mask)) // 5),
        ),
    ]:
        a = overlap[np.triu(ids, k=1)]
        stats.append(
            {
                "comparison": kind,
                "pairs": len(a),
                "mean_common": a.mean(),
                "median_common": np.median(a),
                "minimum": a.min(),
                "maximum": a.max(),
                "mean_jaccard": np.mean(a / (200 - a)),
            }
        )
    return {"selection": common, "overlap": pd.DataFrame(stats)}


def extrapolate(x, c, y):
    rows = []
    for k in ["copd", "current"]:
        for hold in [1, 0]:
            tr = np.flatnonzero(c[k].values != hold)
            te = np.flatnonzero(c[k].values == hold)
            s = c["current" if k == "copd" else "copd"].values
            # Drop the complete stratum defining the split from the clinical regression.
            cc = c.drop(columns=[k]).values
            pred, _, _ = nested({PRIMARY: x}, cc, y[:, None], tr, te, s, SEED)
            for name, val in pred.items():
                z = val[:, 0]
                loss = (z - y[te]) ** 2
                rows.append(
                    {
                        "held_field": k,
                        "held_value": hold,
                        "method": name,
                        "train": len(tr),
                        "test": len(te),
                        "mse": loss.mean(),
                        "rmse": np.sqrt(loss.mean()),
                        "mae": np.mean(abs(z - y[te])),
                        "bias": (z - y[te]).mean(),
                        "correlation": np.corrcoef(z, y[te])[0, 1]
                        if name != "mean"
                        else np.nan,
                    }
                )
    return pd.DataFrame(rows)


def replay(x, c, y, n_perm):
    clinical = c.values
    strata = (c.copd * 2 + c.current).values.astype(int)
    Y = permuted(clinical, y, n_perm)
    out = {
        k: np.full((REPEATS, len(x), n_perm + 1 if k in (CLINICAL, TOP) else 1), np.nan)
        for k in [TOP, "mean", CLINICAL, "clinical_forest", "clinical_ridge"]
    }
    check = (
        pd.read_csv(HERE / "choices.csv")
        .query("panel=='top100'")
        .set_index(["repeat", "fold"])
    )
    names = []
    coef = []
    for rep in range(REPEATS):
        cv = StratifiedKFold(5, shuffle=True, random_state=SEED + rep)
        for fold, (tr, te) in enumerate(cv.split(x, strata)):
            seed = SEED + 100 * rep + fold + 10
            pred, ctrl, idx, b, pen = selected(x, clinical, Y, tr, te, strata, seed)
            assert check.loc[(rep, fold), "penalty"] == PENALTIES[pen[0]]
            names.append(idx)
            coef.append(b)
            out[TOP][rep, te] = pred
            out[CLINICAL][rep, te] = ctrl
            old, _, _ = nested({PRIMARY: x}, clinical, Y[:, :1], tr, te, strata, seed)
            np.testing.assert_allclose(old[TOP], pred[:, [0]], atol=1e-7)
            for k in ["mean", "clinical_ridge", "clinical_forest"]:
                out[k][rep, te] = old[k]
        print("Checked repeat", rep + 1, flush=True)
    assert all(np.isfinite(a).all() for a in out.values())
    return out, Y, np.vstack(names), np.vstack(coef)


def run(folder, write):
    x, c, y, _, records = load(folder)
    publish(records, False)
    mat = x.to_numpy()
    out, Y, picks, weights = replay(mat, c, y, 199)
    errors = {k: np.square(v[:, :, 0] - y) for k, v in out.items()}
    perf = (
        pd.read_csv(HERE / "performance.csv").query("group=='all'").set_index("method")
    )
    for k, e in errors.items():
        np.testing.assert_allclose(perf.loc[k, "mse"], e.mean())
    diffs = paired({(PRIMARY if k == TOP else k): e for k, e in errors.items()}, c)
    diffs = diffs.loc[diffs.method == PRIMARY].assign(method=TOP)
    a = ((out[CLINICAL] - Y) ** 2).mean(axis=(0, 1))
    b = ((out[TOP] - Y) ** 2).mean(axis=(0, 1))
    prior = pd.read_csv(HERE / "permutations.csv")
    np.testing.assert_allclose(prior.clinical_mse, a)
    delta = a - b
    result = pd.DataFrame(
        {
            "shuffle": range(len(a)),
            "clinical_mse": a,
            "top100_mse": b,
            "reduction": delta,
            "as_good": delta >= delta[0] - 1e-9,
        }
    )
    tables = stability(picks, weights, x.columns)
    tables.update(
        {
            "top100_null": result,
            "top100_paired": diffs,
            "extrapolation": extrapolate(mat, c, y),
        }
    )
    print("Top 100 p", result.as_good.mean(), "unique", len(tables["selection"]))
    print(tables["overlap"].round(3).to_string(index=False))
    print(diffs.loc[diffs.group.isin(["all", "copd"])].round(4).to_string(index=False))
    publish(tables, write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    run(args.folder, args.write)

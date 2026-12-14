"""Evaluate the frozen differentiation estimates on progression and randomized biopsies."""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold

from paired_model import HERE, save
from validate import average_by_fold

DECLINE = HERE.parent / "decline"
sys.path.insert(0, str(DECLINE))
import biopsy
import nested
import participants

MODELS = ["pg3000", "direct", "projected", "ridge", "foxj1"]
CLINICAL = ["clinical", "clinical_forest", "clinical_ridge"]
REFERENCES = ["clinical", "clinical_forest", "direct", "foxj1"]
FRACTIONS = [0.5, 0.75, 1.0]
SEED = 12062026


def weights():
    z = pd.read_csv(HERE / "axes.csv.gz", index_col="gene")
    a = average_by_fold(z, 12)[MODELS]
    assert (
        a.index.is_unique and (a.foxj1 != 0).sum() == 1 and a.loc["FOXJ1", "foxj1"] == 1
    )
    return a


def features(x, a):
    common = x.columns.intersection(a.index)
    assert x.columns.is_unique and a.index.is_unique and len(common) > 1000
    w = a.loc[common]
    d = np.linalg.norm(w.values, axis=0)
    if (d == 0).any():
        raise ValueError("Missing scoring axis")
    y = x.loc[:, common].values @ (w.values / d)
    return {name: y[:, [i]] for i, name in enumerate(a)}, len(common)


def direction(x, c, y, ix, penalty):
    """Held labels never enter the adjusted training slope. Zero means no RNA effect selected."""
    z = nested.design(c[ix], len(ix))
    obs = np.column_stack([x[ix, 0], y[ix, 0]])
    xr, yr = (obs - z @ (np.linalg.pinv(z) @ obs)).T
    std = np.sqrt(np.mean(xr**2))
    if std < 1e-8:
        return 0.0, 0.0
    gov = xr / std
    raw = (gov @ yr) / len(ix)
    # nested.grid divides the Gram matrix by feature count, which is one here.
    value = raw / (1 + penalty / len(ix))
    return raw, value


def run_folds(data, c, y):
    strata = (c.copd * 2 + c.current).to_numpy(dtype=int)
    cov = c.to_numpy()
    Y = np.asarray(y).reshape(-1, 1)
    assert Y.shape == (len(c), 1)
    estimates = {
        f: {k: np.full((nested.REPEATS, len(c)), np.nan) for k in CLINICAL + MODELS}
        for f in FRACTIONS
    }
    fits = []
    for rep in range(nested.REPEATS):
        folds = StratifiedKFold(5, shuffle=True, random_state=nested.SEED + rep)
        for fold, (train, test) in enumerate(folds.split(cov, strata)):
            seed = nested.SEED + 100 * rep + fold + 10
            for fraction, idx in [(1.0, train), *nested.subsets(train, strata, seed)]:
                forecasts, selected, _ = nested.nested(
                    data, cov, Y, idx, test, strata, seed
                )
                for name in CLINICAL + MODELS:
                    buffer = estimates[fraction][name]
                    assert np.isnan(buffer[rep, test]).all()
                    buffer[rep, test] = forecasts[name][:, 0]
                for name in MODELS:
                    pen = nested.PENALTIES[selected[name][0]]
                    raw, value = direction(data[name], cov, Y, idx, pen)
                    fits.append((fraction, len(idx), rep, fold, name, pen, raw, value))
        print("repeat", rep + 1, flush=True)
    return estimates, pd.DataFrame(
        fits,
        columns=[
            "fraction",
            "train_n",
            "repeat",
            "fold",
            "model",
            "penalty",
            "raw_per_sd",
            "slope_per_sd",
        ],
    )


def summarize(c, y, result, fits):
    groups = participants.groups(c)
    groups.update(
        {f"copd_{s}": groups["copd"] & groups[s] for s in ["former", "current"]}
    )
    rows = []
    differences = []
    for f, tables in result.items():
        errors = {
            name: np.square(zz - np.asarray(y).reshape(1, -1)).mean(0)
            for name, zz in tables.items()
        }
        assert all(np.isfinite(t).all() for t in errors.values())
        for group, mask in groups.items():
            n = mask.sum()
            assert n >= 2
            indices = np.random.default_rng(SEED).integers(n, size=(10000, n))
            for name, e in errors.items():
                x = e[mask]
                s = fits[(fits.fraction == f) & (fits.model == name)]
                rows.append(
                    {
                        "fraction": f,
                        "group": group,
                        "model": name,
                        "n": n,
                        "rmse": np.sqrt(x.mean()),
                        "mse": x.mean(),
                        "positive_raw": (s.raw_per_sd > 0).mean(),
                        "positive": (s.slope_per_sd > 0).mean(),
                        "zero": (s.slope_per_sd == 0).mean(),
                    }
                )
                if name not in MODELS:
                    continue
                for ref in REFERENCES:
                    r = errors[ref][mask]
                    gain = 1 - x.mean() / r.mean()
                    draws = 1 - x[indices].mean(1) / r[indices].mean(1)
                    lo, hi = np.quantile(draws, [0.025, 0.975])
                    differences.append(
                        (f, group, name, ref, n, gain, lo, hi, (x < r).sum())
                    )
    summary = pd.DataFrame(rows)
    # Ensure identical clinical fits in the earlier experiment.
    prior = pd.read_csv(DECLINE / "performance.csv")
    for name in CLINICAL:
        for g in ("all", "copd"):
            p = prior[(prior.method == name) & (prior.group == g)].mse.item()
            q = summary[
                (summary.fraction == 1) & (summary.model == name) & (summary.group == g)
            ].mse.item()
            np.testing.assert_allclose(p, q, rtol=1e-7)
    return summary, pd.DataFrame(
        differences,
        columns=[
            "fraction",
            "group",
            "model",
            "reference",
            "n",
            "gain",
            "low",
            "high",
            "fewer_errors",
        ],
    )


def interventions(folder, a):
    rows = []
    for i, (name, data) in enumerate(biopsy.comparisons(folder)):
        start, change, b, _, _ = data
        for model, w in a.items():
            ix = start.columns.intersection(w.index)
            if np.linalg.norm(w.loc[ix]) == 0:
                rows.append(
                    {"comparison": name, "model": model, "p": 1.0, "estimable": False}
                )
                continue
            row, _ = biopsy.evaluate(data, w, 31924 + i)
            y = change[ix].to_numpy() @ w.loc[ix].to_numpy()
            sign = np.sign(biopsy.contrast(b) @ y)
            count = sum(
                np.sign(biopsy.contrast(np.delete(b, j)) @ np.delete(y, j)) != sign
                for j in range(len(y))
            )
            rows.append(
                {
                    "comparison": name,
                    "model": model,
                    "estimable": True,
                    "omit_flips": count,
                    **row,
                }
            )
    z = pd.DataFrame(rows)
    assert len(z) == 7 * len(MODELS)
    z["holm"] = biopsy.holm(z.p)
    return z


def decide(d, summary, z):
    s = pd.read_csv(HERE / "summary.csv")
    s = s[(s["limit"] == 12) & (s.subset == "all")].set_index(["study", "method"])
    c = d[(d.fraction == 1) & (d.group == "copd") & (d.model == "pg3000")].set_index(
        "reference"
    )
    p = summary[
        (summary.fraction == 1)
        & (summary.group == "copd")
        & (summary.model == "pg3000")
    ].positive.item()
    t = z[(z.comparison == "fluticasone_6mo") & (z.model == "pg3000")].iloc[0]
    r = {
        "smaller_held_mse": s.loc[("differentiation", "pg3000"), "mse"]
        < s.loc[("differentiation", "direct"), "mse"],
        "better_atlas_cosine_lower_limit": s.loc[
            ("cilia_vs_Basal", "pg3000"), "cos_low"
        ]
        > 0,
        "time_order_at_least_direct": s.loc[("time", "pg3000"), "ordered"]
        >= s.loc[("time", "direct"), "ordered"],
        "clinical_gain": (c.loc[REFERENCES[:2], "gain"] >= 0.05).all(),
        "clinical_positive_lower_limits": (c.loc[REFERENCES[:2], "low"] > 0).all(),
        "better_than_mean_and_marker": (c.loc[REFERENCES[2:], "gain"] > 0).all(),
        "selected_positive_slope_80pct": p >= 0.8,
        "fluticasone_6mo": t.estimable
        and t.effect > 0
        and t.holm < 0.05
        and t.omit_min > 0,
    }
    return pd.DataFrame(list(r.items()), columns=["criterion", "met"])


def execute(folder, write):
    a = weights()
    x, c, y, _, _ = participants.load(folder)
    data, n = features(x, a)
    print(n, "mapped", flush=True)
    estimates, fits = run_folds(data, c, y)
    summary, differences = summarize(c, y, estimates, fits)
    treatment = interventions(folder, a)
    checks = decide(differences, summary, treatment)
    save("clinical_folds.csv", fits, write)
    save("clinical_error.csv", summary, write)
    save("clinical_difference.csv", differences, write)
    save("biopsies.csv", treatment, write)
    save("transfer_decision.csv", checks, write)
    print(
        summary.query("group=='copd' and fraction==1").round(4).to_string(index=False)
    )
    print(
        treatment.query("comparison=='fluticasone_6mo'")[
            ["model", "effect", "low", "high", "p", "holm"]
        ]
        .round(3)
        .to_string(index=False)
    )
    print(checks.to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    execute(a.folder, a.write)

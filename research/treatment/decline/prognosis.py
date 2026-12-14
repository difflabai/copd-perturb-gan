"""Clinical-vs-RNA comparison with fixed holdouts, repeated nulls and aggregate outputs."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from nested import CLINICAL, PENALTIES, PRIMARY, REPEATS, SEED, fit
from participants import groups, load, publish

BASELINES = ("mean", CLINICAL, "clinical_ridge", "clinical_forest")


def summarize(e, y, c):
    tables = []
    total = []
    errors = {}
    for name, z in e.items():
        v = z[:, :, 0]
        errors[name] = (v - y) ** 2
        for rep, pred in enumerate(v):
            total.append(
                {
                    "method": name,
                    "repeat": rep,
                    "mse": np.mean((pred - y) ** 2),
                    "mae": np.mean(abs(pred - y)),
                    "spearman": spearmanr(pred, y).statistic,
                }
            )
        for key, b in groups(c).items():
            target = y[b]
            forecast = v[:, b]
            avg = forecast.mean(axis=0)
            mse = errors[name][:, b].mean()
            tables.append(
                {
                    "method": name,
                    "group": key,
                    "n": len(target),
                    "mse": mse,
                    "rmse": np.sqrt(mse),
                    "mae": abs(forecast - target).mean(),
                    "bias": np.mean(forecast - target),
                    "avg_mse": np.mean((avg - target) ** 2),
                    "avg_mae": np.mean(abs(avg - target)),
                    "avg_spearman": spearmanr(avg, target).statistic,
                    "avg_pearson": np.corrcoef(avg, target)[0, 1],
                }
            )
    return pd.DataFrame(tables), pd.DataFrame(total), errors


def paired(errors, c):
    rng = np.random.default_rng(SEED + 7)
    rows = []
    for key, b in groups(c).items():
        n = b.sum()
        idx = rng.integers(n, size=(10000, n))
        for name, err in errors.items():
            if name == CLINICAL:
                continue
            for baseline in BASELINES if name == PRIMARY else (CLINICAL,):
                y = errors[baseline][:, b]
                d = y - err[:, b]
                delta = d.mean(axis=0)
                omit = (delta.sum() - delta) / (n - 1)
                lo, hi = np.quantile(delta[idx].mean(axis=1), [0.025, 0.975])
                rows.append(
                    {
                        "method": name,
                        "baseline": baseline,
                        "group": key,
                        "n": n,
                        "reduction": d.mean(),
                        "fraction_lower": d.mean() / y.mean(),
                        "lo": lo,
                        "hi": hi,
                        "omit_min": omit.min(),
                        "omit_max": omit.max(),
                        "repeat_wins": (d.mean(axis=1) > 1e-9).sum(),
                        "participant_wins": (delta > 1e-9).sum(),
                    }
                )
    return pd.DataFrame(rows)


def null(e, Y):
    base = ((e[CLINICAL] - Y) ** 2).mean(axis=(0, 1))
    test = ((e[PRIMARY] - Y) ** 2).mean(axis=(0, 1))
    delta = base - test
    tail = delta >= delta[0] - 1e-9
    return pd.DataFrame(
        {
            "permutation": np.arange(len(base)),
            "clinical_mse": base,
            "rna_mse": test,
            "reduction": delta,
            "as_good": tail,
        }
    ), tail.mean()


def decision(pairs, p):
    df = pairs.loc[pairs.method == PRIMARY]
    all_rows = df.loc[df.group.eq("all")]
    clinical = df.loc[df.baseline.eq(CLINICAL)].set_index("group")
    assert set(all_rows.baseline) == set(BASELINES)
    values = {
        "min_pct_improvement": 100 * all_rows.fraction_lower.min(),
        "repeats_better": clinical.loc["all", "repeat_wins"],
        "copd_improvement": clinical.loc["copd", "reduction"],
        "lower_limit": clinical.loc["all", "lo"],
        "permutation_p": p,
    }
    return pd.DataFrame(
        [
            {"metric": k, "observed": v, "passes": ok}
            for (k, v), ok in zip(
                values.items(),
                [
                    values["min_pct_improvement"] >= 5,
                    values["repeats_better"] >= 7,
                    values["copd_improvement"] > 0,
                    values["lower_limit"] > 0,
                    p < 0.05,
                ],
                strict=True,
            )
        ]
    )


def learning(performance, sizes):
    size = pd.DataFrame(sizes).groupby("fraction").n.mean()
    a = performance.loc[performance.group == "all"].set_index("method")
    rows = []
    for f, n in size.items():
        k = "" if f == 1 else "_" + str(f)
        for m in [CLINICAL, PRIMARY]:
            rows.append(
                {
                    "fraction": f,
                    "mean_training_n": n,
                    "model": m,
                    **a.loc[m + k, ["rmse", "mse", "mae", "avg_spearman"]].to_dict(),
                }
            )
    return pd.DataFrame(rows)


def mean_weights(x, fitted):
    fixed = int(np.flatnonzero(PENALTIES == 1)[0])
    assert len(fitted) == 5 * REPEATS
    return pd.DataFrame(
        {
            "gene": x.columns,
            "tuned": np.mean([b[:, j] for _, _, j, b in fitted], axis=0),
            "fixed": np.mean([b[:, fixed] for _, _, _, b in fitted], axis=0),
        }
    )


def run(folder, write):
    x, c, y, p, t = load(folder)
    publish(t, False)
    e, Y, models, choices, sizes = fit(x, c, y, p)
    assert Y.shape == (134, 200)
    perf, repeats, errors = summarize(e, y, c)
    diffs = paired(errors, c)
    permutations, pval = null(e, Y)
    decisions = decision(diffs, pval)
    curve = learning(perf, sizes)
    print(
        perf.loc[perf.group.eq("all"), ["method", "rmse", "mae", "avg_spearman"]]
        .round(3)
        .to_string(index=False)
    )
    print(decisions.to_string(index=False))
    print("Qualifies:", decisions.passes.all())
    publish(
        {
            "performance": perf,
            "repeats": repeats,
            "paired": diffs,
            "choices": pd.DataFrame(choices),
            "permutations": permutations,
            "decision": decisions,
            "learning": curve,
            "mean_weights": mean_weights(x, models),
        },
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    run(args.folder, args.write)

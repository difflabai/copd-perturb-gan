"""Freeze UK model means for the two CAT groups available in rehabilitation."""

import argparse
import json
from pathlib import Path

import numpy as np
from fit import cat_group
from scipy.stats import pearsonr, spearmanr
from sklearn.metrics import roc_auc_score

ROOT = Path(__file__).resolve().parent


def freeze():
    people = np.genfromtxt(ROOT / "changes.csv", delimiter=",", names=True)
    cat, lcq = people["cat_change"], people["lcq_change"]
    association = {
        "n": len(lcq),
        "pearson": float(pearsonr(cat, lcq).statistic),
        "spearman": float(spearmanr(cat, lcq).statistic),
        "auc_lcq_to_cat2": float(roc_auc_score(cat <= -2, lcq)),
    }
    fold_means = []
    for fold in range(4):
        y = lcq[people["fold"] != fold]
        c = cat[people["fold"] != fold]
        group = cat_group(c)
        bins = [y[group == k] for k in range(3)]
        ols = np.polyval(np.polyfit(c, y, 1), c)
        forecasts = {
            "pooled": np.full(len(y), y.mean()),
            "continuous_cat": ols,
            "empirical_bin": np.array([d.mean() for d in bins])[group],
            "shrunk_bin": np.array(
                [(d.sum() + 5 * y.mean()) / (len(d) + 5) for d in bins]
            )[group],
        }
        for variant in ("primary", "challenger"):
            means = []
            for seed in (22, 251):
                with np.load(
                    ROOT / "weights" / f"fold{fold}-{variant}-{seed}.npz"
                ) as w:
                    means.append(
                        w["draws"].mean(1, dtype=np.float64) * w["sd"] + w["mean"]
                    )
            forecasts[variant] = np.mean(means, axis=0)[group]
        fold_means.append(
            {
                k: [float(v[c <= -2].mean()), float(v[c > -2].mean())]
                for k, v in forecasts.items()
            }
        )
    averages = {
        k: np.mean([f[k] for f in fold_means], axis=0).tolist() for k in fold_means[0]
    }
    return association, {
        "groups": ["CAT improved at least 2", "CAT improved less than 2 or worsened"],
        "fold_means": fold_means,
        "means": averages,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    for name, value in zip(("uk_transfer", "group_forecasts"), freeze(), strict=True):
        data = json.dumps(value, indent=2, allow_nan=False) + "\n"
        file = ROOT / (name + ".json")
        if args.write:
            file.write_text(data)
        else:
            assert file.read_text() == data

"""Estimate site- and admission-adjusted descriptive steroid associations."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from cohort import FEATURES, cohort, endpoints, save, source
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler


def estimate(x, a, y):
    use = x.std(0) > 1e-10
    design = StandardScaler().fit_transform(x[:, use])
    model = LogisticRegression(penalty=None, max_iter=500, solver="lbfgs", tol=1e-10)
    p = model.fit(design, a).predict_proba(design)[:, 1]
    w = np.where(a, 1 - p, p)
    means = []
    ess = []
    before = []
    after = []
    for arm in (0, 1):
        mask = a == arm
        weight = w[mask]
        means.append(np.average(y[mask], weights=weight))
        ess.append(weight.sum() ** 2 / (weight @ weight))
        before.append(design[mask].mean(0))
        after.append(np.average(design[mask], weights=weight, axis=0))
    # Standardize with the pooled unweighted within-group SD.
    pooled = np.sqrt((design[a == 0].var(0) + design[a == 1].var(0)) / 2)
    assert np.all(pooled > 0)
    return {
        "n": len(y),
        "steroid_n": a.sum(),
        "untreated_risk": means[0],
        "steroid_risk": means[1],
        "difference": means[1] - means[0],
        "ess_untreated": ess[0],
        "ess_steroid": ess[1],
        "max_smd_before": np.max(np.abs(before[1] - before[0]) / pooled),
        "max_smd_after": np.max(np.abs(after[1] - after[0]) / pooled),
    }


def associations(frame, outcome):
    sites = pd.get_dummies(frame.hospital, drop_first=True)
    x = np.column_stack([frame[FEATURES].to_numpy(float), sites])
    a = frame.steroid.to_numpy()
    y = outcome.to_numpy(int)
    wheeze = frame.wheeze.to_numpy()

    def fit(idx):
        return [
            estimate(x[i], a[i], y[i])
            for i in [idx, idx[wheeze[idx] == 0], idx[wheeze[idx] == 1]]
        ]

    idx = np.arange(len(frame))
    estimates = fit(idx)

    def differences(fits):
        values = [f["difference"] for f in fits]
        return [*values, values[2] - values[1]]

    groups = list(frame.groupby(["hospital", "wheeze"]).indices.values())
    rng = np.random.default_rng(871)
    samples = []
    for _ in range(1000):
        boot = np.concatenate([rng.choice(g, len(g), replace=True) for g in groups])
        samples.append(differences(fit(boot)))
    estimates.append({"difference": differences(estimates)[-1]})
    out = pd.DataFrame(estimates)
    out.insert(0, "group", ["all", "no_wheeze", "wheeze", "wheeze_minus_no_wheeze"])
    out["lo"], out["hi"] = np.quantile(samples, [0.025, 0.975], axis=0)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    path = source(args.cache)
    frame = endpoints(path, cohort(path), development_only=False)
    save(associations(frame, ~frame.delayed), "associations.csv", args.write)

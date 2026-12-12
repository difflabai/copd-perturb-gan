"""Secondary robustness checks for the direction in the published brushing figures."""

import itertools

import numpy as np
import pandas as pd
from scipy.stats import fisher_exact

from brush import HERE, endpoints, holm, publish, relabelings, value


def adjusted(data, allocations):
    # One binary indicator per potential allocation. Residualize both the
    # predictor and outcome against the intercept and corresponding baseline.
    a = data[:, 0]
    y = data[:, 1]
    X = np.column_stack((np.ones(len(a)), a))
    resid = np.eye(len(a)) - X @ np.linalg.pinv(X)
    g = allocations @ resid
    den = np.sum(g * g, axis=1)
    assert np.all(den > 1e-12)
    return g @ y / den


def influence(data, arm):
    rows = []
    for omit in [None, *range(len(arm))]:
        use = (
            np.arange(len(arm)) != omit if omit is not None else np.ones(len(arm), bool)
        )
        x = data[use]
        idx = arm[use].astype(bool)
        q, p = x[idx], x[~idx]
        change = np.diff(q, axis=1).mean() - np.diff(p, axis=1).mean()
        rows.append(
            [
                change,
                adjusted(x, idx[None, :])[0],
                adjusted(np.log2(x), idx[None, :])[0],
            ]
        )
    return np.array(rows)


def missing_counts(q, p):
    results = []
    # Table 1 of the clinical report has nine and five. The final brush
    # figures have seven and four. Only count direction, never fill magnitudes.
    for i, j in itertools.product(range(3), range(2)):
        a, b = q + i, p + j
        results.append(
            {
                "missing_quercetin_up": i,
                "missing_placebo_up": j,
                "gap": a / 9 - b / 5,
                "p": fisher_exact([[a, 9 - a], [b, 5 - b]]).pvalue,
            }
        )
    return pd.DataFrame(results)


def sensitivity():
    data = endpoints()
    axes = pd.read_csv(HERE / "axes.csv")
    scores = pd.read_csv(HERE / "changes.csv").set_index("gene")
    arm = (relabelings() > 0).astype(float)
    out = []
    lost = []
    for r in axes.itertuples():
        resolved = scores.loc[r.gene, "separable"]
        if not resolved:
            continue
        pts = data[r.figure]
        x = value(r, pts)
        p, q = [int(np.sum(z[:, 1] > z[:, 0])) for z in (x[:4], x[4:])]
        record = {
            "gene": r.gene,
            "p_up": p,
            "q_up": q,
            "p_sign": fisher_exact([[q, 7 - q], [p, 4 - p]]).pvalue,
        }
        changes = influence(x, arm[0])
        for j, method in enumerate(["change", "baseline_adjusted", "log_adjusted"]):
            record[method] = changes[0, j]
            record[method + "_omit_min"] = changes[1:, j].min()
            record[method + "_omit_max"] = changes[1:, j].max()
            if j:
                v = adjusted(x if j == 1 else np.log2(x), arm)
                assert np.isclose(v[0], changes[0, j])
                record[method + "_p"] = np.mean(np.abs(v) >= abs(v[0]) - 1e-12)
        out.append(record)
        lost.append(missing_counts(q, p).assign(gene=r.gene))
    result = pd.DataFrame(out)
    for key in ("p_sign", "baseline_adjusted_p", "log_adjusted_p"):
        result[key + "_holm"] = holm(
            np.r_[result[key], np.ones(len(axes) - len(result))]
        )[: len(result)]
    return {"stability": result, "missing": pd.concat(lost, ignore_index=True)}


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write", action="store_true")
    results = sensitivity()
    print(results["stability"].set_index("gene").loc[["ELF3", "HOXB2"]].T.round(4))
    print(results["missing"].query('gene=="ELF3"').round(4).to_string(index=False))
    publish(results, ap.parse_args().write)

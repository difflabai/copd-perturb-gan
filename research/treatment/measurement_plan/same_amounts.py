"""A post-hoc comparison of order within exact amounts, including sensitivity to growth."""

import argparse

import numpy as np
import pandas as pd

from common import HERE, PINS, SEEDS, load, publish, scope
from response import MAIN, REF, WIDE
from response_check import COMPARE, IDENT, check_lock


def pairs(data):
    a, b = np.triu_indices(len(data), 1)
    labels = data.minimum.to_numpy()
    doses = data[["low", "high"]].to_numpy()
    fam = data.family.to_numpy()
    ok = (fam[a] != fam[b]) & (labels[a] != labels[b])
    ok &= (doses[a] == doses[b]).all(axis=1)
    return a[ok], b[ok]


def win(x, y, a, b):
    # Tied predictions receive half credit. Tied outcomes do not identify an order.
    return (1 + np.sign(x[a] - x[b]) * np.sign(y[a] - y[b])[:, None]) * 0.5


def bootstrap(data, a, b, hits):
    families, index = np.unique(data.family.to_numpy(), return_inverse=True)
    if not len(a):
        return np.empty((0, hits.shape[1]))
    rng = np.random.default_rng(20261217)
    samples = rng.integers(0, len(families), (2000, len(families)))
    results = []
    for start in range(0, 2000, 64):
        freq = np.array(
            [
                np.bincount(draw, minlength=len(families))
                for draw in samples[start : start + 64]
            ]
        )
        counts = freq[:, index[a]] * freq[:, index[b]]
        sums = counts.sum(1)
        valid = sums > 0
        results.append((counts[valid].astype(float) @ hits) / sums[valid, None])
    return np.concatenate(results)


def check_order(data, d, panel, setting):
    a, b = pairs(data)
    if len(a) == 0:
        return []
    i = np.unique(np.r_[a, b])
    y = data.minimum.to_numpy()
    x = data[COMPARE].to_numpy()
    hits = win(x, y, a, b)
    boot = bootstrap(data, a, b, hits)
    # The amount term must cancel. A score separated by a rounding artifact would fail the equality check.
    for method in [*SEEDS, *REF[1:]]:
        u = COMPARE.index("Old " + method)
        v = COMPARE.index("Centered " + method)
        if not np.array_equal(hits[:, u], hits[:, v]):
            raise ValueError("Removing a common amount term altered a comparison")
    n_groups = data.iloc[i].groupby(["low", "high"]).ngroups
    result = []
    for pos, name in enumerate(COMPARE):
        refs = ["absolute"]
        if name in SEEDS:
            refs.extend([*REF, "Old " + name, "Weaker median"])
        for against in refs:
            delta = hits[:, pos]
            draws = boot[:, pos]
            if against != "absolute":
                delta = delta - hits[:, COMPARE.index(against)]
                draws = draws - boot[:, COMPARE.index(against)]
            low, high = np.quantile(draws, [0.025, 0.975])
            result.append(
                {
                    "disease": d,
                    "panel": panel,
                    "subset": setting,
                    "rule": name,
                    "against": against,
                    "eligible": len(data),
                    "drugs": len(i),
                    "families": data.iloc[i].family.nunique(),
                    "amount_pairs": n_groups,
                    "comparisons": len(a),
                    "credit": delta.sum(),
                    "accuracy_or_difference": delta.mean(),
                    "low": low,
                    "high": high,
                    "draws": len(draws),
                }
            )
    return result


def run(check):
    rows = []
    details = []
    for d in PINS:
        folder = HERE / d / "response"
        check_lock(folder)
        bio = load(scope(d) / "paired_levels/outcomes.csv")
        pred = load(folder / "predictions.csv.gz")
        combined = bio.merge(pred, on=IDENT, validate="1:1")
        if len(combined) != len(bio):
            raise ValueError("Missing target")
        for panel in [MAIN, WIDE]:
            t = combined[combined.panel.eq(panel)].sort_values("key", ignore_index=True)
            for label, u in [
                ("all", t),
                ("without nearby warnings", t[~t.nearby_warning]),
            ]:
                rows.extend(check_order(u, d, panel, label))
            if panel == MAIN:
                a, b = pairs(t)
                columns = [*SEEDS, *REF]
                correct = win(t[columns].to_numpy(), t.minimum.to_numpy(), a, b)
                for pos, (j, k) in enumerate(zip(a, b, strict=True)):
                    x, y = t.loc[j], t.loc[k]
                    details.append(
                        dict(
                            disease=d,
                            low_uM=x.low,
                            high_uM=x.high,
                            a=x.key,
                            b=y.key,
                            name_a=x["name"],
                            name_b=y["name"],
                            family_a=x.family,
                            family_b=y.family,
                            score_a=x.minimum,
                            score_b=y.minimum,
                            warning_a=x.nearby_warning,
                            warning_b=y.nearby_warning,
                            **dict(zip(columns, correct[pos], strict=True)),
                        )
                    )
    rows = pd.DataFrame(rows)
    details = pd.DataFrame(details)
    publish("same_amounts.csv", rows, check)
    publish("comparisons_at_same_levels.csv", details, check)
    print("Matched order comparisons", details.groupby("disease").size().to_dict())


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    run(p.parse_args().check)

"""Test whether treatment interactions improve predictions on other GLUCOLD participants."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from clinical import BASE, EXTRA, SEED, TIMES, data, design, save

MODELS = ["mean", "arm_means", "clinical", "fixed", "smoking", "interactions"]
REPEATS = 20


def folds(a, seed, fraction):
    """Nested training fractions, stratified on the assigned arm only."""
    rng = np.random.default_rng(seed)
    split = [np.array_split(rng.permutation(np.flatnonzero(a == v)), 4) for v in [0, 1]]
    for i in range(4):
        tr = []
        te = []
        for group in split:
            idx = rng.permutation(
                np.concatenate([p for j, p in enumerate(group) if i != j])
            )
            tr.append(idx[: round(len(idx) * fraction)])
            te.append(group[i])
        yield np.concatenate(tr), np.concatenate(te)


def fit(x, a, y, z, b, p):
    """y contains training outcomes only. a and b identify the training and held arms."""
    n = len(y)
    assert n == len(x) == len(a) and len(z) == len(b)
    assert 0 < p < 1 and set(a) == set(b) == {0.0, 1.0}
    base, end = design(x[:, : len(BASE)], z[:, : len(BASE)])
    main, held = design(x, z)
    treat = np.c_[np.ones(n), a - p]
    new = np.c_[np.ones(len(b)), b - p]
    simple = np.c_[treat, base]
    ols = np.linalg.lstsq(simple, y, rcond=1.0e-10)[0]
    u = np.c_[treat, main]
    penalty = np.diag(np.r_[0.0, 0.0, np.full(main.shape[1], n)])
    coef = np.linalg.solve(u.T @ u + penalty, u.T @ y)
    resid = y - u @ coef
    common = np.c_[new, held] @ coef
    predictions = [
        np.full(len(b), y.mean()),
        new @ np.linalg.lstsq(treat, y, rcond=1.0e-10)[0],
        np.c_[new, end] @ ols,
        common,
    ]
    pack = BASE.index("packyear")
    pack_tr, pack_te = design(x[:, [pack]], z[:, [pack]])
    for dat, test in [(pack_tr, pack_te), (main, held)]:
        tr = (a - p)[:, None] * dat
        te = (b - p)[:, None] * test
        for label in (0, 1):
            offset = tr[a == label].mean(axis=0)
            tr[a == label] -= offset
            te[b == label] -= offset
        alpha = n * p * (1 - p)
        preds = np.linalg.solve(tr.T @ tr + alpha * np.eye(tr.shape[1]), tr.T @ resid)
        predictions.append(common + te @ preds)
    return np.column_stack(predictions)


def errors(x, a, y, fraction=1.0, repeats=REPEATS):
    p = a.mean()
    e = np.empty((repeats, len(y), len(MODELS)))
    pairs = []
    sizes = []
    for j in range(repeats):
        seen = []
        for tr, te in folds(a, SEED + j, fraction):
            seen.extend(te)
            assert not set(tr) & set(te)
            sizes.append(len(tr))
            pred = fit(x[tr], a[tr], y[tr], x[te], a[te], p)
            residual = pred - y[te, None]
            e[j, te] = residual
            # Predict both sides of the same held active-placebo difference.
            pos = residual[a[te] == 1]
            neg = residual[a[te] == 0]
            pairs.append(
                (pos[:, None, :] - neg[None, :, :]).reshape(-1, len(MODELS)) ** 2
            )
        assert sorted(seen) == list(range(len(y)))
    return e, np.vstack(pairs).mean(axis=0), np.mean(sizes)


def gain(squared):
    return 100 * (1 - squared[..., 5] / squared[..., 3])


def bootstrap(sq, arm):
    rng = np.random.default_rng(SEED)
    idx = np.hstack(
        [
            rng.choice(
                np.flatnonzero(arm == v), size=(10000, np.sum(arm == v)), replace=True
            )
            for v in [0, 1]
        ]
    )
    return np.quantile(gain(sq[idx].mean(axis=1)), [0.025, 0.975])


def evaluate(d, endpoint):
    keep = d.dropna(subset=[endpoint])
    x = keep[[*BASE, *EXTRA]].values
    a = keep.arm.values
    y = keep[endpoint].values
    rows = []
    for fraction in [0.5, 0.75, 1.0]:
        e, pairs, n = errors(x, a, y, fraction)
        squared = (e**2).mean(axis=0)
        avg = squared.mean(axis=0)
        per_split = (e**2).mean(axis=1)
        for k, name in enumerate(MODELS):
            rows.append(
                {
                    "period": endpoint,
                    "fraction": fraction,
                    "n": len(y),
                    "training_average": n,
                    "model": name,
                    "mse": avg[k],
                    "rmse": np.sqrt(avg[k]),
                    "mae": np.abs(e[:, :, k]).mean(),
                    "pair_rmse": np.sqrt(pairs[k]),
                    "gain_pct": 100 * (1 - avg[k] / avg[3]),
                    "better_splits": (per_split[:, k] < per_split[:, 3]).sum(),
                }
            )
    result = pd.DataFrame(rows)
    if endpoint != "to30":
        return result, None, None
    by_split = pd.DataFrame(
        {
            "repeat": np.arange(REPEATS) + 1,
            "fixed": per_split[:, 3],
            "interactions": per_split[:, 5],
            "gain_pct": gain(per_split),
        }
    )
    lower, upper = bootstrap(squared, a)
    drops = []
    for i in range(len(y)):
        keep = np.arange(len(y)) != i
        z, _, _ = errors(x[keep], a[keep], y[keep])
        drops.append(gain((z**2).mean(axis=(0, 1))))
    tests = {
        "gain_five": gain(avg) >= 5,
        "beats_clinical": avg[5] < avg[2],
        "split_wins": (gain(per_split) > 0).sum() >= 15,
        "pairs": pairs[5] < pairs[3],
        "lower_positive": lower > 0,
        "every_omission": min(drops) > 0,
    }
    decision = {
        "endpoint": endpoint,
        "gain": gain(avg),
        "lo": lower,
        "hi": upper,
        "minimum_omission": min(drops),
        "maximum_omission": max(drops),
        "positive_omissions": sum(np.array(drops) > 0),
        "n_omissions": len(drops),
        **tests,
        "qualifies": all(tests.values()),
    }
    return result, by_split, pd.DataFrame([decision])


def main(file, write):
    d = data(file)
    results = []
    for period in TIMES:
        r, detail, gate = evaluate(d, period)
        results.append(r)
        if gate is not None:
            save("splits", detail, write)
            save("decision", gate, write)
            print(gate.round(3).to_string(index=False))
    full = pd.concat(results, ignore_index=True)
    save("prediction", full, write)
    print(full[full.fraction.eq(1)].round(3).to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    main(args.file, args.write)

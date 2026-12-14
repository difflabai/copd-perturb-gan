"""Forecast changes under the randomized arm, leaving whole participants out."""

import numpy as np
from sklearn.ensemble import RandomForestRegressor

from trials import FEATURES, cli, load, save

SEED = 103201
RULES = [
    "constant",
    "arm",
    "distance_arm",
    "additive",
    "interaction",
    "forest",
    "same_main",
]


def splits(a, thirds):
    for i in range(len(a)):
        rng = np.random.default_rng(SEED + i)
        us = []
        for val in [0, 1]:
            idx = np.flatnonzero((a == val) & (np.arange(len(a)) != i))
            us.extend(rng.permutation(idx)[: round(len(idx) * thirds / 3)])
        yield np.sort(us), i


def estimate(x, a, y, held, arm, seed=SEED, trees=300):
    scale = x.std(axis=0)
    scale[scale < 1e-12] = 1
    z = (x - x.mean(axis=0)) / scale
    test = (held - x.mean(axis=0)) / scale
    centered = a - 0.5
    v = np.column_stack((np.ones(len(z)), centered, z, z * centered[:, None]))
    obs = np.r_[1, arm - 0.5, test, test * (arm - 0.5)]
    k = z.shape[1]
    reg = np.r_[0, 0, np.full(k, 10), np.full(k, 30)]
    out = {"constant": y.mean()}
    for name, end in [
        ("arm", 2),
        ("distance_arm", 3),
        ("additive", 2 + k),
        ("interaction", 2 + 2 * k),
    ]:
        X = v[:, :end]
        penalty = np.diag(reg[:end]) if name in ("additive", "interaction") else 0
        b = np.linalg.solve(X.T @ X + penalty, X.T @ y)
        out[name] = obs[:end] @ b
        if name == "interaction":
            # Keep intercept, prognosis and common treatment coefficient from
            # the interaction model, replacing the heterogeneous term by zero.
            out["same_main"] = obs[: 2 + k] @ b[: 2 + k]
            uplift = b[1] + test @ b[2 + k :]
    forest = RandomForestRegressor(
        n_estimators=trees, min_samples_leaf=5, random_state=seed, n_jobs=1
    )
    out["forest"] = forest.fit(np.column_stack((a, x)), y).predict(
        np.r_[arm, held][None, :]
    )[0]
    return out, uplift


def forecast(t, key, thirds, trees=300):
    x = t[FEATURES[key]].to_numpy(float)
    a = t.extra.to_numpy(float)
    y = (t.walk_post - t.walk).to_numpy()
    p = {k: np.full(len(t), np.nan) for k in RULES}
    contrast = []
    n = []
    for u, i in splits(a, thirds):
        result, hetero = estimate(x[u], a[u], y[u], x[i], a[i], SEED + i, trees)
        for k, value in result.items():
            p[k][i] = value
        n.append(len(u))
        contrast.append(hetero)
    if not np.isfinite(list(p.values())).all():
        raise ValueError("Incomplete prediction")
    rows = []
    for rule, pred in p.items():
        d = pred - y
        rows.append(
            {
                "trial": key,
                "thirds": thirds,
                "test_n": len(a),
                "median_train_n": np.median(n),
                "model": rule,
                "mse": (d * d).mean(),
                "rmse": np.sqrt((d * d).mean()),
                "mae": np.abs(d).mean(),
                "bias_extra": d[a == 1].mean(),
                "bias_control": d[a == 0].mean(),
            }
        )
    return rows, np.array(contrast)


def run_one(t, key):
    rows = []
    gains = []
    for thirds in [1, 2, 3]:
        scores, contrast = forecast(t, key, thirds)
        rows += scores
        loss = {r["model"]: r["mse"] for r in scores}
        q = np.quantile(contrast, [0.1, 0.5, 0.9])
        gains.append(
            dict(
                trial=key,
                thirds=thirds,
                contrast_q10=q[0],
                contrast_median=q[1],
                contrast_q90=q[2],
                **{
                    f"gain_vs_{b}": 1 - loss["interaction"] / loss[b]
                    for b in ["distance_arm", "additive", "same_main"]
                },
            )
        )
    return rows, gains


def main():
    args = cli(__doc__)
    scores = []
    gains = []
    # Retain our initial, potentially contaminated forecast as an audit only.
    for key in ["acbt", "imt", "acbt_ambiguous"]:
        s, g = run_one(load(args.folder, key.split("_")[0]), key)
        scores += s
        gains += g
    save("prediction", scores, args.write)
    save("interaction", gains, args.write)


if __name__ == "__main__":
    main()

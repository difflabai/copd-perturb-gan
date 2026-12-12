"""Fold-local clinical fits and incremental expression kernels, with efficient null replays."""

import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import StratifiedKFold

from participants import MARKERS, TARGETS

PENALTIES = np.array([np.inf, 100.0, 10.0, 1.0, 0.1, 0.01])
SEED = 12612
PRIMARY = "transcriptome"
CLINICAL = "clinical"
REPEATS = 10


def scale(x, n):
    rms = np.sqrt((x[:n] ** 2).mean(axis=0))
    good = rms > 1e-8
    return x[:, good] / rms[good], rms, good


def design(c, n):
    """Return an intercept and the scaled clinical features. First n rows are training."""
    missing = np.isnan(c)
    values = np.where(missing, np.nanmedian(c[:n], axis=0), c)
    assert np.isfinite(values).all()
    values = np.c_[values, missing.astype(float)]
    x, _, _ = scale(values - values[:n].mean(axis=0), n)
    return np.c_[np.ones(len(c)), x]


def grid(x, y, n, weights=False):
    """One set of train-only estimates can be evaluated for a matrix of response columns."""
    assert x.ndim == 2 and y.ndim == 2 and y.shape[0] == n
    d = x.shape[1]
    z = np.zeros((len(x) - n, len(PENALTIES), y.shape[1]))
    if not d:
        return z, np.zeros((0, len(PENALTIES)))
    # Use the smaller of the feature and person Gram matrices.
    if d < n:
        w, u = np.linalg.eigh(x[:n].T @ x[:n] / d)
        xnew = x[n:] @ u
        uy = u.T @ (x[:n].T @ y) / d
        base = u if weights else None
    else:
        w, u = np.linalg.eigh(x[:n] @ x[:n].T / d)
        xnew = x[n:] @ x[:n].T @ u / d
        uy = u.T @ y
        base = (x[:n].T @ u) / d if weights else None
    inv = 1 / (np.maximum(w, 0)[:, None] + PENALTIES[None, :])
    for j in range(1, len(PENALTIES)):
        z[:, j] = (xnew * inv[:, j]) @ uy
    beta = base @ (inv * uy[:, [0]]) if weights else None
    return z, beta


def blocks(x, p):
    keep = lambda names: [i for i, g in enumerate(x.columns) if g in names]
    arr = x.to_numpy(dtype=float)
    return {
        PRIMARY: arr,
        "markers": arr[:, keep(MARKERS)],
        "targets": arr[:, keep(TARGETS)],
        "all_directions": p.to_numpy(),
        **{s: p[[s]].to_numpy() for s in p},
    }


def splitgrid(data, c, y, train, test, outer=False, main_only=False):
    """Do not load held outcomes. Transform each fold using only its training rows."""
    n = len(train)
    ix = np.r_[train, test]
    a = design(c[ix], n)
    pinv = np.linalg.pinv(a[:n])
    obs = y[train]
    fitted = a @ (pinv @ obs)
    residual = obs - fitted[:n]
    out = {CLINICAL: fitted[n:, None, :]}
    if not main_only:
        mean = obs[:, [0]].mean()
        out["mean"] = np.full((len(test), 1, 1), mean)
        out["clinical_ridge"] = mean + grid(a[:, 1:], obs[:, [0]] - mean, n)[0]
    beta = None
    for name, panel in data.items():
        full = name == PRIMARY
        if main_only and not full:
            continue
        x = panel[ix]
        v, rms, keep = scale(x - a @ (pinv @ x[:n]), n)
        r = residual if full else residual[:, [0]]
        estimate, b = grid(v, r, n, weights=full and outer)
        out[name] = estimate + fitted[n:, None, : estimate.shape[-1]]
        if full and outer:
            beta = np.zeros((len(rms), len(PENALTIES)))
            beta[keep] = b / rms[keep, None]
        if full and not main_only:
            assoc = np.abs(v[:n].T @ residual[:, 0])
            selected = np.argsort(-assoc, kind="stable")[:100]
            out["top100"] = grid(v[:, selected], r[:, [0]], n)[0] + fitted[n:, None, :1]
    return out, beta, a


def choose(errors):
    # Treat numerical ties as equal. The grid starts with no RNA and then shrinks less.
    return np.argmax(errors <= errors.min(axis=0, keepdims=True) + 1e-10, axis=0)


def nested(data, c, y, train, test, strata, seed, main_only=False):
    assert not set(train) & set(test)
    folds = StratifiedKFold(4, shuffle=True, random_state=seed)
    losses = {}
    for tr, te in folds.split(train, strata[train]):
        preds, _, _ = splitgrid(data, c, y, train[tr], train[te], main_only=main_only)
        for name, p in preds.items():
            if p.shape[1] == 1:
                continue
            score = ((p - y[train[te], None, : p.shape[-1]]) ** 2).sum(axis=0)
            losses[name] = losses.get(name, 0.0) + score
    selected = {k: choose(v) for k, v in losses.items()}
    grids, beta, a = splitgrid(data, c, y, train, test, outer=True, main_only=main_only)
    predictions = {}
    for k, t in grids.items():
        if k in selected:
            predictions[k] = t[:, selected[k], np.arange(t.shape[-1])]
        else:
            predictions[k] = t[:, 0, :]
    if not main_only:
        forest = RandomForestRegressor(
            n_estimators=250,
            min_samples_leaf=6,
            max_features=0.75,
            random_state=seed,
            n_jobs=1,
        )
        forest.fit(a[: len(train), 1:], y[train, 0])
        predictions["clinical_forest"] = forest.predict(a[len(train) :, 1:])[:, None]
    return predictions, selected, beta


def permuted(c, y, n_perm):
    """Residual permutations under the clinical-only model. Column 0 is unchanged."""
    a = design(c, len(c))
    fitted = a @ (np.linalg.pinv(a) @ y)
    residual = y - fitted
    rng = np.random.default_rng(SEED)
    return np.column_stack(
        [y, *[fitted + rng.permutation(residual) for _ in range(n_perm)]]
    )


def subsets(train, strata, seed):
    """Nested random subsets within each stratum for reduced-sample learning curves."""
    rng = np.random.default_rng(seed)
    shuffles = [
        rng.permutation(train[strata[train] == key]) for key in np.unique(strata[train])
    ]
    for fraction in (0.5, 0.75):
        yield (
            fraction,
            np.concatenate([g[: max(4, round(len(g) * fraction))] for g in shuffles]),
        )


def fit(x, c, y, p, n_perm=199, repeats=REPEATS, curves=True):
    data = blocks(x, p)
    strata = (c.copd * 2 + c.current).to_numpy(dtype=int)
    c = c.to_numpy()
    Y = permuted(c, y, n_perm)
    estimates = {}
    fitted = []
    rows = []
    sizes = []
    for rep in range(repeats):
        folds = StratifiedKFold(5, shuffle=True, random_state=SEED + rep)
        for fold, (tr, te) in enumerate(folds.split(c, strata)):
            seed = SEED + 100 * rep + fold + 10
            forecasts, selected, beta = nested(data, c, Y, tr, te, strata, seed)
            for key, idcs in selected.items():
                rows.append(
                    {
                        "repeat": rep,
                        "fold": fold,
                        "panel": key,
                        "penalty": PENALTIES[idcs[0]],
                    }
                )
            fitted.append((rep, fold, selected[PRIMARY][0], beta))
            sizes.append({"fraction": 1.0, "n": len(tr)})
            if curves:
                for fraction, idx in subsets(tr, strata, seed):
                    sizes.append({"fraction": fraction, "n": len(idx)})
                    pred, _, _ = nested(
                        data, c, Y[:, :1], idx, te, strata, seed, main_only=True
                    )
                    for name, z in pred.items():
                        forecasts[f"{name}_{fraction}"] = z
            for k, t in forecasts.items():
                if k not in estimates:
                    estimates[k] = np.full((repeats, *Y.shape[:1], t.shape[1]), np.nan)
                assert np.isnan(estimates[k][rep, te]).all()
                estimates[k][rep, te] = t
        print(
            f"Completed {rep + 1} of {repeats} splits of all participants", flush=True
        )
    assert all(np.isfinite(a).all() for a in estimates.values())
    return estimates, Y, fitted, rows, sizes

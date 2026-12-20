"""Leave one participant out of each forecast. All slopes are loss in mL/year."""

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import RandomForestRegressor

BASIC = ["age", "male", "pack_years", "fev1_pct"]
EXTRA = ["ratio", "asthma", "inhaler"]
CLIN = "clinical"
PLUS = "clinical+model"
FOREST = "forest"
RIDGE = "ridge"
MORE = "extended"
BASES = ["direct", "compressed", "complete"]
SEED = 20261220
MIN = 1.0e-10


def scale(x, ix):
    """Create a design using only rows ix for all fitted parameters."""
    vals = np.asarray(x, float)
    if vals.ndim != 2 or np.isinf(vals).any() or len(ix) != len(set(ix)):
        raise ValueError("Invalid data or duplicate training person")
    keep = ~np.isnan(vals[ix]).all(0)
    v = vals[:, keep]
    missing = np.isnan(v)
    if missing.any():
        v = np.where(missing, np.nanmedian(v[ix], axis=0), v)
        v = np.column_stack([v, missing.astype(float)])
    u = v - v[ix].mean(0)
    sd = v[ix].std(0)
    ok = sd > MIN
    return np.column_stack([np.ones(len(vals)), u[:, ok] / sd[ok]])


def split(n, test):
    if not 0 <= test < n:
        raise ValueError("Bad test index")
    return np.delete(np.arange(n), test)


def smoother(x, ix, test, penalty=0.0):
    if len(np.intersect1d(ix, test)) or len(ix) < 2 or penalty < 0:
        raise ValueError("Invalid split")
    z = scale(x, ix)
    v = z[ix]
    if penalty:
        reg = np.eye(v.shape[1]) * penalty
        reg[0, 0] = 0
        op = np.linalg.solve(v.T @ v + reg, v.T)
    else:
        op = np.linalg.pinv(v)
    return z[test] @ op


def leaveout(x, penalty=0.0):
    n = len(x)
    q = np.zeros((n, n))
    for j in range(n):
        ix = split(n, j)
        q[j, ix] = smoother(x, ix, [j], penalty)[0]
    if not np.allclose(q.sum(1), 1) or np.diag(q).any() or not np.isfinite(q).all():
        raise ValueError("Invalid prediction weights")
    return q


def forest(x, y):
    out = np.empty(len(y))
    for j in range(len(y)):
        ix = split(len(y), j)
        z = scale(x, ix)[:, 1:]
        model = RandomForestRegressor(
            n_estimators=250,
            min_samples_leaf=6,
            max_features=0.75,
            random_state=12612,
            n_jobs=1,
        )
        out[j] = model.fit(z[ix], y[ix]).predict(z[[j]])[0]
    return out


def record(pred, y, ref, **tag):
    if (
        not np.isfinite(np.column_stack((pred, y, ref))).all()
        or pred.shape != y.shape
        or ref.shape != y.shape
    ):
        raise ValueError("Unpaired scores")
    a = np.abs(pred - y)
    b = np.abs(ref - y)
    err = np.mean(a * a)
    return dict(
        **tag,
        n=len(a),
        mse=err,
        rmse=np.sqrt(err),
        mae=a.mean(),
        wins=int((a + MIN < b).sum()),
        ties=int((np.abs(a - b) < MIN).sum()),
        gain=1 - err / np.mean(b * b),
        absolute_gain=b.mean() - a.mean(),
    )


def omit(x, z, y):
    rows = []
    for i in range(len(y)):
        ix = split(len(y), i)
        target = y[ix]
        base = leaveout(x[ix]) @ target
        extra = leaveout(z[ix]) @ target
        rows.append(record(extra, target, base))
    lo = pd.DataFrame(rows)
    extreme = int(abs(y).argmax())
    return {
        "removals": len(y),
        "minimum": lo.gain.min(),
        "maximum": lo.gain.max(),
        "positive": int((lo.gain > 0).sum()),
        "minimum_absolute": lo.absolute_gain.min(),
        "maximum_absolute": lo.absolute_gain.max(),
        "omit_largest": lo.gain.iloc[extreme],
        "omit_largest_absolute": lo.absolute_gain.iloc[extreme],
    }


def nulls(x, score, y, raw, weight, perm=4999, shuffled=999):
    if not np.allclose(raw @ weight, score, rtol=1.0e-11, atol=1.0e-11):
        raise ValueError("Wrong expression panel")
    a, b = [
        np.random.default_rng(seed) for seed in np.random.SeedSequence(SEED).spawn(2)
    ]
    design = scale(x, np.arange(len(y)))
    fitted = design @ np.linalg.lstsq(design, y, rcond=None)[0]
    residual = y - fitted
    both = np.column_stack(
        [y, *[fitted + a.permutation(residual) for _ in range(perm)]]
    )
    base = leaveout(x)
    augmented = leaveout(np.column_stack([x, score]))
    improvement = np.mean(
        (base @ both - both) ** 2 - (augmented @ both - both) ** 2, axis=0
    )
    # Compare observed improvement with reordering the 10,487 gene weights.
    reference = base @ y
    other = []
    # No missing data in the primary stratum. Use the OLS deletion identity.
    if np.isnan(x).any():
        raise ValueError("Use explicit imputation for missing data")
    p = design @ np.linalg.pinv(design)
    err = (reference - y) ** 2
    for i in range(shuffled):
        v = raw @ b.permutation(weight)
        q = v - p @ v
        q = q / np.linalg.norm(q)
        forecast = y - (residual - q * (q @ residual)) / (1 - np.diag(p) - q * q)
        if i < 3:
            np.testing.assert_allclose(
                forecast,
                leaveout(np.column_stack([x, v])) @ y,
                rtol=1.0e-9,
                atol=1.0e-8,
            )
        other.append((err - (forecast - y) ** 2).mean())
    rows = []
    for name, ref in [("residual", improvement[1:]), ("genes", np.asarray(other))]:
        if not np.isfinite(ref).all():
            raise ValueError("Nonfinite null")
        above = int((ref >= improvement[0] - MIN).sum())
        rows.append(
            {
                "comparison": name,
                "delta_mse": improvement[0],
                "draws": len(ref),
                "at_least": above,
                "add_one": (above + 1) / (len(ref) + 1),
                "median": np.median(ref),
                "q95": np.quantile(ref, 0.95),
            }
        )
    return pd.DataFrame(rows)


def stability(x, risk, raw_risk, loss):
    def coef(z, ix):
        s = z[ix]
        design = np.column_stack(
            [np.ones(len(ix)), (s - s.mean()) / s.std(ddof=1), x[ix]]
        )
        if np.linalg.matrix_rank(design) != design.shape[1]:
            raise ValueError("Rank deficiency")
        return np.linalg.lstsq(design, loss[ix], rcond=None)[0][1]

    n = len(loss)
    leave = [coef(risk, split(n, i)) for i in range(n)]
    return {
        "n": n,
        "spearman": spearmanr(risk, loss).statistic,
        "slope": coef(risk, np.arange(n)),
        "unranked_slope": coef(raw_risk, np.arange(n)),
        "omit_min": min(leave),
        "omit_max": max(leave),
    }


def sizes(x, z, y, repeats=20):
    rng = np.random.default_rng(np.random.SeedSequence(SEED).spawn(3)[2])
    budget = [12, 20, 28, len(y) - 1]
    out = np.zeros((len(budget), repeats, 2, len(y)))
    for r in range(repeats):
        for j in range(len(y)):
            ids = rng.permutation(split(len(y), j))
            for k, b in enumerate(budget):
                # Use the same train and test people across sizes and methods.
                sub = ids[:b]
                for f, v in enumerate((x, z)):
                    out[k, r, f, j] = (smoother(v, sub, [j]) @ y[sub]).item()
    stats = []
    for b, scores in zip(budget, out, strict=True):
        a, c = scores.transpose(1, 0, 2)
        if b == len(y) - 1:
            for real, val in ((x, a), (z, c)):
                np.testing.assert_allclose(
                    val,
                    np.tile(leaveout(real) @ y, (repeats, 1)),
                    atol=1.0e-7,
                    rtol=1.0e-8,
                )
        base_sq = (a - y) ** 2
        new_sq = (c - y) ** 2
        stats.append(
            {
                "training": b,
                "orders": repeats if b != len(y) - 1 else 1,
                "clinical_rmse": base_sq.mean() ** 0.5,
                "model_rmse": new_sq.mean() ** 0.5,
                "gain": 1 - new_sq.mean() / base_sq.mean(),
                "wins": int((new_sq.mean(1) < base_sq.mean(1)).sum())
                if b != len(y) - 1
                else int(new_sq.mean() < base_sq.mean()),
            }
        )
    return pd.DataFrame(stats)

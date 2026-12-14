"""Trial-specific estimates on retained pairs and randomized denominator bounds."""

import numpy as np
from scipy import stats

from trials import ASSIGNED, ENDPOINTS, cli, load, save


def fit(x, y, a, interaction=False, hc=True):
    # Center on this population so the interaction sensitivity gives a
    # standardized comparison. No outcome is used to choose the specification.
    cols = [np.ones(len(y)), a, x - x.mean(axis=0)]
    if interaction:
        cols.append(a * cols[2])
    z = np.column_stack(cols)
    df = len(y) - z.shape[1]
    inv = np.linalg.inv(z.T @ z)
    p = inv @ z.T
    b = p @ y
    error = y - z @ b
    if hc:
        leverage = (z * p.T).sum(axis=1)
        se = np.linalg.norm(p[1] * error / (1 - leverage))
    else:
        se = np.sqrt(inv[1, 1] * (error @ error) / df)
    radius = stats.t.ppf(0.975, df) * se
    return {
        "diff": b[1],
        "lo": b[1] - radius,
        "hi": b[1] + radius,
        "p": 2 * stats.t.sf(abs(b[1] / se), df),
    }


def holm(probs):
    idx = np.argsort(probs)
    raw = np.asarray(probs)[idx] * np.arange(len(probs), 0, -1)
    return np.minimum(1, np.maximum.accumulate(raw))[np.argsort(idx)]


def effects(key, t):
    estimates = []
    arms = []
    a = t.extra.to_numpy()
    for k in ENDPOINTS[key]:
        x = t[k].to_numpy()
        y = t[k + "_post"].to_numpy()
        delta = y - x
        for j in [1, 0]:
            m = a == j
            d = delta[m]
            arms.append(
                {
                    "trial": key,
                    "endpoint": k,
                    "extra": j,
                    "n": m.sum(),
                    "baseline": x[m].mean(),
                    "baseline_sd": x[m].std(ddof=1),
                    "post": y[m].mean(),
                    "post_sd": y[m].std(ddof=1),
                    "mean_delta": d.mean(),
                    "sd_delta": d.std(ddof=1),
                    "minimum": d.min(),
                    "maximum": d.max(),
                }
            )
        main = fit(x, y, a)
        residual = fit(x, y, a, True)
        raw = stats.ttest_ind(delta[a == 1], delta[a == 0], equal_var=False)
        ci = raw.confidence_interval()
        omit = []
        for j in range(len(a)):
            m = np.arange(len(a)) != j
            omit.append(fit(x[m], y[m], a[m])["diff"])
        estimates.append(
            dict(
                trial=key,
                endpoint=k,
                **main,
                holm=np.nan,
                ordinary_p=fit(x, y, a, hc=False)["p"],
                interacted=residual["diff"],
                int_lo=residual["lo"],
                int_hi=residual["hi"],
                omit_min=min(omit),
                omit_max=max(omit),
                raw=delta[a == 1].mean() - delta[a == 0].mean(),
                raw_lo=ci.low,
                raw_hi=ci.high,
            )
        )
    for d, p in zip(estimates[1:], holm([z["p"] for z in estimates[1:]]), strict=True):
        d["holm"] = p
    return estimates, arms


def interval(n, total):
    low, high = stats.binomtest(int(n), int(total)).proportion_ci(method="wilson")
    return n / total, low, high


def binary(u, n, v, m):
    """Newcombe score interval, independent arms, no continuity correction."""
    x, lx, hx = interval(u, n)
    y, ly, hy = interval(v, m)
    return {
        "extra_success": u,
        "extra_n": n,
        "control_success": v,
        "control_n": m,
        "difference": x - y,
        "lo": x - y - np.hypot(x - lx, hy - y),
        "hi": x - y + np.hypot(hx - x, y - ly),
        "fisher": stats.fisher_exact([[u, n - u], [v, m - v]]).pvalue,
    }


def bounds(key, endpoint, u, n, v, m, assigned=None):
    a, b = assigned or ASSIGNED[key]
    if a < n or b < m:
        raise ValueError("More records than randomized")
    rows = []
    for approach, data in [
        ("available", (u, n, v, m)),
        ("worst", (u, a, v + b - m, b)),
        ("best", (u + a - n, a, v, b)),
    ]:
        rows.append(
            dict(trial=key, endpoint=endpoint, missing=approach, **binary(*data))
        )
    return rows


def responses(key, t):
    change = t.walk_post - t.walk
    tests = {}
    for val in [600, 1100] if key == "steps" else [25, 30]:
        tests[f"walk{val}"] = change >= val
        if key == "acbt":
            tests[f"walk{val}_cat2"] = (change >= val) & (t.cat - t.cat_post >= 2)
    if key == "acbt":
        tests["cat2"] = t.cat - t.cat_post >= 2
    out = []
    for k, hit in tests.items():
        a = hit[t.extra == 1]
        b = hit[t.extra == 0]
        out.extend(bounds(key, k, a.sum(), a.size, b.sum(), b.size))
    return out


def main():
    args = cli(__doc__)
    estimates = []
    arms = []
    counts = []
    for key in ["acbt", "imt"]:
        t = load(args.folder, key)
        values, groups = effects(key, t)
        estimates += values
        arms += groups
        counts += responses(key, t)
    counts += bounds("steps", "target", 20, 38, 12, 35)
    save("effects", estimates, args.write)
    save("arms", arms, args.write)
    save("responses", counts, args.write)


if __name__ == "__main__":
    main()

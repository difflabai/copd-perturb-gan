"""Exact finite-panel comparisons for two concentrations on the same compound."""

from collections import defaultdict
from itertools import combinations, product
from math import comb

import numpy as np
from scipy.stats import rankdata


def uniforms(hit_low, hit_high, low, k=5):
    """Count equally likely sets of unique parents carrying exactly low lower-dose choices."""
    n = len(hit_low)
    assert len(hit_high) == n and 0 <= low <= k <= n
    counts = {(0, 0, 0): 1}
    for a, b in zip(hit_low, hit_high, strict=True):
        update = defaultdict(int, counts)
        for (i, j, h), c in counts.items():
            if i < low:
                update[i + 1, j, h + int(a)] += c
            if j < k - low:
                update[i, j + 1, h + int(b)] += c
        counts = update
    mass = [counts.get((low, k - low, t), 0) for t in range(k + 1)]
    assert sum(mass) == comb(n, k) * comb(k, low)
    return np.array(mass, dtype=float) / sum(mass)


def swaps(first, second):
    """Condition paired indicator swaps on fixed list sizes. Rank-pairing is a sensitivity."""
    assert len(first) == len(second) > 0
    a = first.sort_values("rank").set_index("name").hit.astype(int)
    b = second.sort_values("rank").set_index("name").hit.astype(int)
    assert a.index.is_unique and b.index.is_unique
    shared = a.index.intersection(b.index)
    fixed = (a.loc[shared] - b.loc[shared]).tolist()
    left = a.drop(shared).tolist()
    right = b.drop(shared).tolist()
    rest = left + right
    observed = int(a.sum() - b.sum())
    delta = [2 * sum(t) - sum(rest) for t in combinations(rest, len(left))]
    exact = [
        sub + sum(signs)
        for sub in delta
        for signs in product(*[(v, -v) for v in fixed])
    ]
    match = fixed + [l - r for l, r in zip(left, right, strict=True)]
    by_rank = [sum(signs) for signs in product(*[(v, -v) for v in match])]
    assert observed in exact and observed in by_rank and len(by_rank) == 2 ** len(a)
    assert len(exact) == 2 ** len(shared) * comb(len(rest), len(left))
    return {
        "overlap": len(shared),
        "extra_hits": observed,
        "assignments": len(exact),
        "p": np.mean(np.array(exact) >= observed),
        "p_rank": np.mean(np.array(by_rank) >= observed),
    }


def intervals(first, second, k=5):
    a, b = [g.set_index("name").hit.astype(float) for g in (first, second)]
    ids = a.index.union(b.index)
    hits = np.stack([s.reindex(ids).values for s in (a, b)], axis=1)
    rng = np.random.default_rng(411)
    w = rng.multinomial(len(ids), np.full(len(ids), 1 / len(ids)), size=10000)
    den = w @ np.isfinite(hits)
    valid = den.min(axis=1) > 0
    yield_rate = (w[valid] @ np.nan_to_num(hits)) / den[valid]
    delta = k * (yield_rate[:, 0] - yield_rate[:, 1])
    assert np.abs(delta).max() <= k
    lo, hi = (
        np.percentile(delta, [2.5, 97.5]) if np.ptp(delta) > 0 else (np.nan, np.nan)
    )
    return {"boot_valid": valid.sum(), "low": lo, "high": hi}


def holm_pair(ps):
    x = np.array(ps)
    assert x.shape == (2,) and np.all((0 <= x) & (x <= 1))
    order = np.argsort(x)
    out = x.copy()
    out[order] = np.minimum(1, np.maximum.accumulate(x[order] * np.array([2, 1])))
    return out


def correlation(x, y, draws):
    keep = np.isfinite(x) & np.isfinite(y)

    def across(vals):
        ranked = rankdata(vals, axis=1, nan_policy="omit")
        centered = ranked - np.nanmean(ranked, axis=1, keepdims=True)
        with np.errstate(invalid="ignore", divide="ignore"):
            return centered / np.sqrt(np.nansum(centered**2, axis=1, keepdims=True))

    indices = np.vstack([np.arange(len(x)), draws])
    left, right = [across(np.where(keep, v, np.nan)[indices]) for v in (x, y)]
    rho = np.nansum(left * right, axis=1)
    rho[~np.isfinite(left * right).any(axis=1)] = np.nan
    lo, hi = np.nanpercentile(rho[1:], [2.5, 97.5])
    return {"n": int(keep.sum()), "spearman": rho[0], "lower": lo, "upper": hi}

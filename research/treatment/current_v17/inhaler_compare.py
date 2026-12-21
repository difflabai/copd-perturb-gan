"""Estimate differences over people. Comparisons reusing the same person are dependent."""

from itertools import product

import numpy as np
import pandas as pd
from scipy.stats import t

SEED = 21122026
N = 5000


def weights(n, rng):
    if n < 3:
        raise ValueError("Not enough people")
    draws = rng.integers(0, n, (N, n))
    out = np.zeros((N, n))
    np.add.at(out, (np.arange(N)[:, None], draws), 1)
    return out / n


def intervals(x):
    return np.quantile(x, [0.025, 0.975], axis=0)


def pattern(status, treatment):
    rng = np.random.default_rng(SEED)
    out = {}
    index = []
    for tag, mask in [("current", ~status), ("former", status)]:
        one = np.flatnonzero(mask & treatment)
        zero = np.flatnonzero(mask & ~treatment)
        index.extend([*one, *zero])
        out[tag] = one, zero, weights(len(one), rng), weights(len(zero), rng)
    if sorted(index) != list(range(len(status))):
        raise ValueError("Unmatched smoking labels")
    return out


def effects(n, design):
    boot = np.zeros((N, n))
    point = np.zeros(n)
    leave = np.zeros((n, n))
    for one, zero, w1, w0 in design.values():
        for ids, w, s in [(one, w1, 0.5), (zero, w0, -0.5)]:
            boot[:, ids] = w * s
            point[ids] = s / len(ids)
            leave[:, ids] = point[ids]
            leave[np.ix_(ids, ids)] = (1 - np.eye(len(ids))) * s / (len(ids) - 1)
    for a in (point, boot, leave):
        np.testing.assert_allclose(a.sum(-1), 0, atol=1e-12)
        np.testing.assert_allclose(np.abs(a).sum(-1), 2)
    return point, boot, leave


def compare(z, design):
    if z.ndim != 2 or not np.isfinite(z).all():
        raise ValueError("Missing person projection")
    results = {}
    for label, (one, zero, w1, w0) in design.items():
        a, b = z[one], z[zero]
        m, n = len(one), len(zero)
        d = a[:, None, :] - b[None, :, :]
        wins = (d > 0) + 0.5 * (d == 0)
        tot = wins.sum((0, 1))
        rate = tot / (m * n)
        resample = np.einsum(
            "is,ist->it", w1, (w0 @ wins.transpose(2, 1, 0)).transpose(1, 2, 0)
        )
        leave = np.broadcast_to(rate, z.shape).copy()
        leave[one] = (tot - wins.sum(1)) / ((m - 1) * n)
        leave[zero] = (tot - wins.sum(0)) / (m * (n - 1))
        results[label] = {"fraction": rate, "draws": resample, "omit": leave}
    a, b = results["former"], results["current"]
    results["balanced"] = {k: (a[k] + b[k]) / 2 for k in a}
    results["difference"] = {k: a[k] - b[k] for k in a}
    return results


def estimates(z, status, treatment):
    # Columns use current controls as the reference. Equivalent to four cell means.
    u, v = status.astype(float), treatment.astype(float)
    x = np.column_stack([np.ones(len(z)), u, v, u * v])
    if np.linalg.matrix_rank(x) < 4:
        raise ValueError("Missing group")
    inv = np.linalg.pinv(x)
    coef = inv @ z
    leverage = np.sum(x * inv.T, axis=1)
    adj = (z - x @ coef) / (1 - leverage[:, None])
    bound = t.ppf(0.975, len(z) - 4)
    out = {}
    for key, k in [
        ("current", 0.0),
        ("former", 1.0),
        ("balanced", 0.5),
        ("difference", None),
    ]:
        c = (
            np.array([0.0, 0.0, 0.0, 1.0])
            if k is None
            else np.array([0.0, 0.0, 1.0, k])
        )
        p = c @ coef
        std = np.linalg.norm((c @ inv)[:, None] * adj, axis=0)
        minus = p - (c @ inv)[:, None] * adj
        out[key] = {
            "change": p,
            "hc3_low": p - bound * std,
            "hc3_high": p + bound * std,
            "omit_min_mean": minus.min(0),
            "omit_max_mean": minus.max(0),
        }
    return out


def results(header, method, z, treat, former, design, ref=()):
    parts = compare(z, design)
    mean = estimates(z, former, treat)
    out = []
    paired = []
    for name, d in parts.items():
        lo, hi = intervals(d["draws"])
        info = dict(**header, group=name)
        rows = dict(
            **info,
            method=method,
            fraction=d["fraction"],
            low=lo,
            high=hi,
            omit_min=d["omit"].min(0),
            omit_max=d["omit"].max(0),
            **mean[name],
        )
        if name in design:
            i, j, *_ = design[name]
            a = z[i]
            b = z[j]
            pairs = a[:, None, :] - b[None, :, :]
            rows.update(
                treated=len(i),
                control=len(j),
                pairs=len(i) * len(j),
                matches=d["fraction"] * len(i) * len(j),
                ties=(pairs == 0).sum((0, 1)),
            )
        out.append(pd.DataFrame(rows))
        for i, j in ref:
            ll, hh = intervals(d["draws"][:, i] - d["draws"][:, j])
            paired.append(
                dict(
                    **info,
                    method=method[i],
                    control=method[j],
                    gain=d["fraction"][i] - d["fraction"][j],
                    low=ll,
                    high=hh,
                )
            )
    return pd.concat(out, ignore_index=True), pd.DataFrame(paired)


def bounds(z, design, nt=4, nc=1):
    # Never infer an unrecorded baseline smoking status. Allow every allocation.
    rows = []
    x = np.asarray(z)[:, None]
    for add1, add0 in product(range(nt + 1), range(nc + 1)):
        p = []
        for g, (i, j, *_) in design.items():
            u, v = (add1, add0) if g == "former" else (nt - add1, nc - add0)
            diff = x[i] - x[j].T
            hits = (diff > 0).sum() + 0.5 * (diff == 0).sum()
            total = (len(i) + u) * (len(j) + v)
            p.append((hits / total, 1 - (diff.size - hits) / total))
        (a, b), (c, d) = p
        rows.append(
            {
                "treated_missing": nt,
                "control_missing": nc,
                "treated_former": add1,
                "control_former": add0,
                "current_low": a,
                "current_high": b,
                "former_low": c,
                "former_high": d,
                "balanced_low": (a + c) / 2,
                "balanced_high": (b + d) / 2,
                "diff_low": c - b,
                "diff_high": d - a,
            }
        )
    return pd.DataFrame(rows)


def align(x, v, point, boot, leave):
    x = x - x.mean(-1, keepdims=True)
    score = x @ v.T
    gram = x @ x.T

    def cosine(w):
        size = np.sqrt(((w @ gram) * w).sum(-1))
        if (size <= 1e-12).any() or not np.isfinite(size).all():
            raise ValueError("Invalid response contrast")
        return (w @ score) / size[..., None]

    return cosine(point), cosine(boot), cosine(leave)

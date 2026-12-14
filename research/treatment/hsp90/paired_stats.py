"""Paired donor inference. The inferential unit is always one person within a batch."""

from itertools import product

import numpy as np
import pandas as pd

N = 8
SEED = 731
DRAWS = np.random.default_rng(SEED).integers(N, size=(5000, N))
SIGNS = np.asarray(list(product((-1, 1), repeat=N)), dtype=float)


def unit(x):
    x = np.asarray(x, dtype=float)
    y = x - x.mean(axis=-1, keepdims=True)
    n = np.linalg.norm(y, axis=-1, keepdims=True)
    if not (np.isfinite(n) & (n > 1e-12)).all():
        raise ValueError("Missing or constant profile")
    return y / n


def remove(x, along):
    q = unit(x)
    b = unit(along)
    if b.ndim != 1:
        raise ValueError("Expected a common growth direction")
    return unit(q - (q @ b)[..., None] * b)


def ref_stats(by_person):
    """Two-sided |t| is monotone in |sum(x)|/sqrt(sum(x²)) at fixed n.

    This bounded form also handles zero variance in a sign assignment. One
    synchronized flip per donor across all methods includes the identity.
    """
    x = np.asarray(by_person, dtype=float)
    if x.ndim != 2 or x.shape[0] != N or not np.isfinite(x).all():
        raise ValueError("Eight paired people required")
    den = np.linalg.norm(x, axis=0)
    t = np.abs(SIGNS @ x) / np.where(den > 0, den, 1)
    threshold = t[-1] - 1e-12
    return (t >= threshold).mean(0), (t.max(1, keepdims=True) >= threshold).mean(0)


def summary(projections):
    if not projections.columns.is_unique or not projections.index.is_unique:
        raise ValueError("Repeated pair or direction")
    x = projections.to_numpy(dtype=float)
    p, sim = ref_stats(x)
    lo, hi = np.quantile(x[DRAWS].mean(1), [0.025, 0.975], axis=0)
    leave = (x.sum(0) - x) / (N - 1)
    return pd.DataFrame(
        {
            "mean": x.mean(0),
            "positive": (x > 0).sum(0),
            "low": lo,
            "high": hi,
            "omit_low": leave.min(0),
            "omit_high": leave.max(0),
            "exact": p,
            "maxT": sim,
        },
        index=projections.columns,
    )


def opposition(drug, challenge, people=None, cross=True):
    """No occurrence of the held person can enter that person's IL-13 reference."""
    q = np.asarray(people) if people is not None else np.arange(N)
    if len(np.unique(q)) < 2:
        raise ValueError("No external people")
    other = (
        (q[:, None] != q[None, :]).astype(float) if cross else np.ones((len(q), len(q)))
    )
    # Scaling by the number of people drops out on normalizing.
    return -(unit(drug[q]) * unit(other @ challenge[q])).sum(1)


def oppose_stats(drug, challenge):
    if drug.shape != challenge.shape or len(drug) != N:
        raise ValueError("Match donors and genes")
    rows = []
    for cross in (True, False):
        values = opposition(drug, challenge, cross=cross)
        leave = [
            opposition(drug, challenge, np.delete(np.arange(N), i), cross).mean()
            for i in range(N)
        ]
        # Rebuild each held-person reference in every resample, with multiplicities.
        boot = DRAWS if not cross else DRAWS[(DRAWS != DRAWS[:, :1]).any(axis=1)]
        # The inner products below equal those for a recomputed reference
        # without materializing a 5000 by 8 by 971 array.
        a = challenge - challenge.mean(1, keepdims=True)
        b = unit(drug)
        prod = b @ a.T
        gram = a @ a.T
        weights = np.eye(N)[boot].sum(1)
        w = np.repeat(weights[:, None, :], N, axis=1)
        if cross:
            w[:, np.arange(N), np.arange(N)] = 0
        norm = np.sqrt((w * (w @ gram)).sum(2))
        align = -(w * prod).sum(2) / norm
        avg = (align * weights).sum(1) / N
        for j in [0, 9, 1561]:
            np.testing.assert_allclose(
                avg[j], opposition(drug, challenge, boot[j], cross).mean(), atol=1e-12
            )
        lo, hi = np.quantile(avg, [0.025, 0.975])
        rows.append(
            {
                "reference": "other people" if cross else "all people",
                "mean": values.mean(),
                "positive": (values > 0).sum(),
                "low": lo,
                "high": hi,
                "omit_low": min(leave),
                "omit_high": max(leave),
                "draws": len(boot),
            }
        )
    return pd.DataFrame(rows)


def benchmark(x, value, flags):
    """Mid-percentile with repeated or identical predictions counted as half."""
    x = np.array(x, dtype=float)
    if not np.isfinite(x).all() or not np.isfinite(value) or not len(x):
        raise ValueError("Bad comparison")
    tied = np.abs(x - value) <= 1e-12
    higher = (x > value) & ~tied
    row = {
        "n": len(x),
        "higher": higher.sum(),
        "tied": tied.sum(),
        "percentile": 100 * (1 - higher.mean() - 0.5 * tied.mean()),
    }
    if flags is not None:
        if len(flags) != len(x) or not set(flags) <= {"clear", "unknown", "warning"}:
            raise ValueError("Missing flag status")
        for k in ("warning", "unknown"):
            mask = np.array(flags) == k
            row[k + "_fraction"] = mask.mean()
            row[k + "_among_higher"] = mask[higher].mean() if higher.any() else np.nan
    return row

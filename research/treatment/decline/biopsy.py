"""Score treatment comparisons using signed RNA coefficients from disjoint participants."""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from participants import HERE, publish

sys.path.insert(0, str(HERE.parent / "bronchial"))
from sources import study

N_RANDOM = 50000
N_BOOT = 10000


def weights():
    a = pd.read_csv(HERE / "mean_weights.csv", index_col="gene").tuned
    b = pd.read_csv(HERE / "selection.csv", index_col="gene").mean_weight
    assert a.index.is_unique and b.index.is_unique and set(b.index) <= set(a.index)
    return {"transcriptome": a, "top100": b}


def groups(meta, x, base, end, reference, active, paired=False):
    key = "treatment" if paired else "month"
    wide = meta.assign(sample=meta.index).pivot(
        index="id", columns=key, values="sample"
    )[[base, end]]
    if paired:
        arm = pd.Series(1, index=wide.index)
    else:
        arm = meta.groupby("id").arm.first()
        wide = wide.loc[arm.isin([*reference, *active])]
        arm = arm.loc[wide.index].isin(active).astype(int)
    have = wide.notna().all(axis=1)
    included = wide.loc[have]
    a = x.loc[included[base]].reset_index(drop=True)
    d = x.loc[included[end]].reset_index(drop=True) - a
    observed = arm.loc[have].values.astype(bool)
    missing = arm.loc[~have]
    return a, d, observed, int(missing.sum()), int(len(missing) - missing.sum())


def comparisons(folder):
    m, x = study(folder, False)
    for month, arms, name in [
        (6, [1, 3], "fluticasone"),
        (6, [2], "combination"),
        (30, [1], "fluticasone"),
        (30, [2], "combination"),
        (30, [3], "withdrawal"),
    ]:
        yield name + f"_{month}mo", groups(m, x, 0, month, [0], arms)
    yield "continue_vs_withdraw", groups(m, x, 6, 30, [3], [1])
    m, x = study(folder, True)
    yield "budesonide_6h", groups(m, x, "Placebo", "Budesonide", [], [1], True)


def contrast(b):
    if b.all():
        return np.ones(len(b)) / len(b)
    assert b.any()
    return b / b.sum() - (~b) / (~b).sum()


def randomization(b, y, rng, draws=N_RANDOM):
    real = contrast(b) @ y
    if b.all():
        # Use every possible sign flip for the paired acute contrast.
        mask = (np.arange(2 ** len(b))[:, None] >> np.arange(len(b))) & 1
        draws_y = (1 - 2 * mask) @ y / len(b)
        return np.mean(np.abs(draws_y) >= abs(real) - 1e-12)
    count = 1
    for j in range(0, draws, 1000):
        r = rng.random((min(1000, draws - j), len(b)))
        a = np.argpartition(r, b.sum() - 1, axis=1)[:, : b.sum()]
        s = y[a].sum(axis=1)
        d = s / b.sum() - (y.sum() - s) / (~b).sum()
        count += int((np.abs(d) >= abs(real) - 1e-12).sum())
    return count / (draws + 1)


def resample(b, y, rng):
    def mean(values):
        return values[rng.integers(len(values), size=(N_BOOT, len(values)))].mean(
            axis=1
        )

    v = mean(y[b])
    if not b.all():
        v -= mean(y[~b])
    return np.quantile(v, [0.025, 0.975])


def adjust(b, z, y):
    if b.all():
        return np.nan
    d = np.column_stack([np.ones(len(y)), b, z])
    return np.linalg.lstsq(d, y, rcond=None)[0][1]


def holm(p):
    p = np.asarray(p)
    order = np.argsort(p)
    corrected = np.minimum(
        1, np.maximum.accumulate(p[order] * np.arange(len(p), 0, -1))
    )
    return corrected[np.argsort(order)]


def evaluate(data, w, seed):
    start, delta, b, miss_a, miss_b = data
    genes = start.columns.intersection(w.index)
    v = w.loc[genes].to_numpy()
    initial = start[genes].to_numpy() @ v
    scale = initial.std(ddof=1)
    assert scale > 0 and delta.columns.is_unique and start.columns.is_unique
    assert set(delta.columns) == set(start.columns)
    x = delta[genes].to_numpy()
    y = x @ v / scale
    z = (initial - initial.mean()) / scale
    rng = np.random.default_rng(seed)
    p = randomization(b, y, rng)
    lo, hi = resample(b, y, rng)
    d = contrast(b) @ y
    omit = [contrast(np.delete(b, j)) @ np.delete(y, j) for j in range(len(y))]
    contributions = (contrast(b) @ x) * v / scale
    np.testing.assert_allclose(contributions.sum(), d, atol=1e-10)
    order = np.argsort(-np.abs(contributions))
    # A signed stress test for the missing contrasts among participants with any biopsy.
    # Let unobserved participants deviate from the mean in their own arm by one baseline SD.
    radius = miss_a / (b.sum() + miss_a)
    if not b.all():
        radius += miss_b / ((~b).sum() + miss_b)
    data = {
        "genes": len(v),
        "norm_fraction": np.linalg.norm(v) / np.linalg.norm(w),
        "active": b.sum(),
        "reference": (~b).sum(),
        "missing_active": miss_a,
        "missing_reference": miss_b,
        "initial_scale": scale,
        "initial_gap": contrast(b) @ z,
        "active_mean": y[b].mean(),
        "reference_mean": y[~b].mean() if not b.all() else np.nan,
        "effect": d,
        "low": lo,
        "high": hi,
        "p": p,
        "adjusted": adjust(b, z, y),
        "omit_min": min(omit),
        "omit_max": max(omit),
        "missing_low": d - radius,
        "missing_high": d + radius,
        "gene_min": d - contributions.max(),
        "gene_max": d - contributions.min(),
        "largest_gene": genes[order[0]],
        "without_largest": d - contributions[order[0]],
    }
    details = [
        {
            "rank": i + 1,
            "gene": genes[g],
            "contribution": contributions[g],
            "remaining": d - contributions[g],
        }
        for i, g in enumerate(order[:10])
    ]
    return data, details


def run(folder):
    models = weights()
    results = []
    details = []
    for j, (study_key, pairs) in enumerate(comparisons(folder)):
        for model, w in models.items():
            row, items = evaluate(pairs, w, 31924 + j)
            key = {"comparison": study_key, "rule": model}
            results.append({**key, **row})
            details.extend({**key, **r} for r in items)
    t = pd.DataFrame(results)
    assert len(t) == 14
    t["holm"] = holm(t.p)
    return {"transfer": t, "components": pd.DataFrame(details)}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    out = run(args.folder)
    print(
        out["transfer"][
            [
                "comparison",
                "rule",
                "active",
                "reference",
                "effect",
                "low",
                "high",
                "p",
                "holm",
                "adjusted",
            ]
        ]
        .round(4)
        .to_string(index=False)
    )
    publish(out, args.write)

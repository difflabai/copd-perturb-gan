"""Former-smoker check against technical time, retaining all people and all splits."""

import argparse
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr

import former_data as fd
import former_forecast as fc
import former_headers as hdr
import former_later as f
from control_v21 import read

ARCHIVE = {
    56341: "d50f2b9a4aef58636603714fc8d1ac393a74febcff3a9cdb7b152125fccb38b4",
    37147: "c3fad3a70328605cc8513a5423f02cc5f92a12b105cd18a4d043beace885b62a",
}
DATES = (56341, 37147)
BOOT = 5000
SEED = 20261221
METHODS = [fd.MODEL, *fd.BASES]
REF = "clinical"


def block_scan(src, folder, study, ids):
    t, digest = hdr.dates(src, folder, study)
    if digest != ARCHIVE[study] or not ids.is_unique or not ids.isin(t.index).all():
        raise ValueError("Changed headers or unmatched participants")
    s = t.loc[ids]
    if s.scanner.isna().any() or s.scan.isna().any() or s.scanner.nunique() != 1:
        raise ValueError("Unknown acquisition groups")
    day = s.scan.dt.normalize()
    return pd.DataFrame(
        {
            "time": (s.scan - s.scan.min()).dt.total_seconds() / 86400,
            "day": pd.factorize(day, sort=True)[0],
            "month": pd.factorize(day.dt.to_period("M"), sort=True)[0],
            "scanner": pd.factorize(s.scanner)[0],
        },
        index=ids,
    )


def pairs(y, values, select):
    y = np.asarray(y)
    ranks = rankdata(values, method="average")
    if (
        not np.isfinite(ranks).all()
        or len(y) != len(values)
        or not np.isin(y, [0, 1]).all()
    ):
        raise ValueError("Invalid split")
    m, n = int(y.sum()), len(y)

    def auc(s):
        return (s - m * (m + 1) / 2) / (m * (n - m))

    actual = auc(ranks[y == 1].sum())
    all_auc = auc(ranks[select].sum(axis=1))
    hits = int((np.abs(all_auc - 0.5) >= abs(actual - 0.5) - 1e-12).sum())
    return {
        "auc": actual,
        "assignments": len(all_auc),
        "extremes": hits,
        "p": hits / len(all_auc),
    }


def direction(x, v):
    # Difference for a binary variable, linear trend for a continuous measure.
    return fd.ad.unit((v - v.mean()) @ x)


def training(src, folder, genes, axes):
    meta, x = fd.a.inputs(src)["small_former_former"]
    if not x.index.equals(meta.index) or not meta.index.is_unique:
        raise ValueError("Bad training sample")
    dates = block_scan(src, folder, 56341, meta.index)
    y = meta.copd.to_numpy(int)
    if len(y) != 22 or y.sum() != 8:
        raise ValueError("Group changed")
    shared = x.loc[:, genes].to_numpy(float)
    np.testing.assert_allclose(
        direction(shared, y), axes[fd.FORMER, fd.BASES[-1], "all"], atol=1.0e-12
    )
    r = rankdata(shared, axis=1) / len(genes)
    select = np.array(list(combinations(range(22), 8)), dtype=np.int32)
    assert select.shape == (319770, 8)
    result = []
    for name in ["time", "age", "male", "pack_years", "years_quit"]:
        values = (dates if name == "time" else meta)[name].to_numpy()
        v = direction(r, values)
        row = pairs(y, values, select)
        row.update({key: v @ axes[fd.FORMER, key, "all"] for key in METHODS})
        result.append(dict(variable=name, **row))
    layout = []
    for name in ["day", "month", "scanner"]:
        counts = pd.crosstab(dates[name], y).reindex(columns=[0, 1], fill_value=0)
        mixed = (counts > 0).all(axis=1)
        layout.append(
            {
                "source": 56341,
                "block": name,
                "n": len(y),
                "count": len(counts),
                "mixed": int(mixed.sum()),
                "usable": int(counts.loc[mixed].values.sum()),
                "within": int(counts.prod(axis=1).sum()),
                "pairs": 112,
            }
        )
    return result, layout


def thirds(days):
    if len(np.unique(days)) < 3:
        raise ValueError("Need at least three different dates")
    options = []
    for i, j in combinations(np.unique(days)[1:], 2):
        size = np.bincount(np.searchsorted([i, j], days, side="right"))
        options.append((int(np.sum((size * 3 - len(days)) ** 2)), i, j))
    _, a, b = min(options)
    return np.searchsorted([a, b], days, side="right")


def prediction(x, y, group):
    p = np.full(len(y), np.nan)
    for v in np.unique(group):
        test = np.flatnonzero(group == v)
        ix = np.flatnonzero(group != v)
        if len(ix) < 2 or set(group[ix]) & set(group[test]):
            raise ValueError("Cannot separate the samples")
        p[test] = fc.smoother(x, ix, test) @ y[ix]
    if not np.isfinite(p).all():
        raise ValueError("Missing held sample")
    return p


def refit(x, y, ids):
    """Leave every copy of each held person out of weighted least squares.

    For this complete design, centering and rescaling the remaining columns
    cannot change a full-rank OLS prediction. Fall back to direct held fits
    whenever deletion could change the rank. Errors refer to sampled people.
    """
    if len(ids) != len(y) or not np.isfinite(x).all():
        raise ValueError("Expected complete clinical fields")
    u, back, count = np.unique(ids, return_inverse=True, return_counts=True)
    # Fixed raw coordinates, intercept included. No outcome normalization.
    v = np.column_stack([np.ones(len(ids)), x])[u]
    w = np.sqrt(count)
    a = v * w[:, None]
    inv = np.linalg.pinv(a)
    lev = (a * inv.T).sum(1)
    if (
        len(u) <= v.shape[1]
        or (lev > 1 - 1e-7).any()
        or np.linalg.matrix_rank(a) != v.shape[1]
    ):
        return prediction(x[ids], y[ids], ids) - y[ids]
    err = v @ (inv @ (y[u] * w)) - y[u]
    return (err / (1 - lev))[back]


def uncertainty(features, y, adjust, draws):
    base = METHODS[0]
    n = len(y)
    outcomes = []
    nfail = 0
    for i, ids in enumerate([np.arange(n), *draws]):
        errors = {}
        try:
            for k, x in features.items():
                err = refit(x, y, ids)
                if i < 3:
                    np.testing.assert_allclose(
                        err, prediction(x[ids], y[ids], ids) - y[ids], atol=1e-7
                    )
                errors[k] = [np.mean(abs(err)), np.mean(err**2)]
        except (ValueError, np.linalg.LinAlgError):
            if i == 0:
                raise
            nfail += 1
            continue
        outcomes.append(
            [np.array(errors[k]) - errors[base] for k in features if k != base]
        )
    change = np.array(outcomes)
    if not np.isfinite(change).all() or len(change) < 2:
        raise ValueError("Undefined comparisons")
    counts = np.array([len(set(ix)) for ix in draws])
    rows = []
    for i, name in enumerate(k for k in features if k != base):
        for j, key in enumerate(["mae", "mse"]):
            delta = change[1:, i, j]
            lo, hi = np.quantile(delta, [0.025, 0.975])
            rows.append(
                {
                    "time": adjust,
                    "n": n,
                    "compare": name,
                    "metric": key,
                    "original": change[0, i, j],
                    "low": lo,
                    "high": hi,
                    "positive": int((delta > 0).sum()),
                    "sampled": len(draws),
                    "failed": nfail,
                    "min_people": counts.min(),
                    "median_people": np.median(counts),
                    "max_people": counts.max(),
                }
            )
    return rows


def run(src, disarm, folder, check):
    _, c, y, axes, _, _, risk = f.inputs(src, disarm)
    genes = fd.frozen(src, disarm)[0]
    diag, layout = training(src, folder, genes, axes)
    z = fd.a.rep.same_study(src)[0][0]
    # f.inputs also verifies every gene and clinical value in this order.
    ix = f.groups(c)[f.FIRST]
    dates = block_scan(src, folder, 37147, z.index[ix])
    elapsed = dates.time.to_numpy()
    groups = {
        "person": np.arange(len(ix)),
        "day": dates.day.to_numpy(),
        "month": dates.month.to_numpy(),
        "third": thirds(dates.day.to_numpy()),
    }
    x = c[fc.BASIC].to_numpy(float)[ix]
    columns = {k: risk[ix, list(axes).index((fd.FORMER, k, "all"))] for k in METHODS}
    y = y[ix]
    if not np.isfinite(x).all() or len(y) != 33:
        raise ValueError("Panel drift")
    report = []
    uncertainty_table = []
    measures = {"loss": y, "time": elapsed, **dict(zip(fc.BASIC, x.T, strict=True))}
    corr = [
        {"method": k, "variable": h, "r": spearmanr(v, t).statistic}
        for k, v in {**columns, "loss": y, "time": elapsed}.items()
        for h, t in measures.items()
        if k != h
    ]
    ref = read(fd.OUT / "forecasts.csv").set_index("method")
    draws = np.random.default_rng(SEED).integers(0, len(y), size=(BOOT, len(y)))
    for adjust, clin in [(False, x), (True, np.column_stack([x, elapsed]))]:
        features = {
            REF: clin,
            **{k: np.column_stack([clin, v]) for k, v in columns.items()},
        }
        for block, group in groups.items():
            base = prediction(clin, y, group)
            for key, t in features.items():
                row = fc.record(
                    prediction(t, y, group),
                    y,
                    base,
                    block=block,
                    time=adjust,
                    method=key,
                    groups=len(set(group)),
                    max_held=np.bincount(group).max(),
                )
                if not adjust and block == "person":
                    ref_key = {REF: fc.CLIN, fd.MODEL: fc.PLUS}.get(
                        key, f"former+{key}+all"
                    )
                    for metric in ("mae", "mse"):
                        np.testing.assert_allclose(
                            row[metric], float(ref.loc[ref_key, metric]), atol=1e-7
                        )
                report.append(row)
        uncertainty_table.extend(uncertainty(features, y, adjust, draws))
    for name, rows in [
        ("scan_training", diag),
        ("scan_pairs", layout),
        ("scan_correlations", corr),
        ("scan_errors", report),
        ("scan_uncertainty", uncertainty_table),
    ]:
        fd.save(name, pd.DataFrame(rows), check)
        print(name, len(rows), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("src", type=Path)
    p.add_argument("disarm", type=Path)
    p.add_argument("folder", type=Path)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    run(a.src, a.disarm, a.folder, a.check)

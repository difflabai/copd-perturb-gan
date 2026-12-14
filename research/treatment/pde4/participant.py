"""Measure held, within-person airway and blood responses using frozen coefficients."""

import argparse
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binomtest

from axes import COMBO, CONSENSUS, KNOWN, MARGIN, MODEL, NORM_EPS, freeze
from cultures import logged, mapped, read_matrix, symbols
from pilaster import wilson
from visits import DOSES, PATIENT, TISSUES, cohort, samples, save, source


def load(data, genes):
    raw, safe, _ = cohort(data)
    meta, x = read_matrix(source(data, PATIENT), 54675, 495)
    if not x.index.equals(raw.index) or not all(
        "Robust Multichip Average" in z for z in meta["data_processing"][0]
    ):
        raise ValueError("Array labels")
    probe, _ = symbols(data, False)
    y = mapped(logged(x.loc[safe.index], "rma"), probe)
    if (
        not y.index.is_unique
        or not y.columns.equals(genes)
        or not np.isfinite(y.values).all()
    ):
        raise ValueError("Inconsistent chip coverage")
    return safe, y


def strict(x, co):
    if not co.index.is_unique or not x.index.is_unique:
        raise ValueError("Duplicate subject")
    m = co[co.strict]
    ids = [m.a, m.b, m.ua.str[0], m.ub.str[0]]
    keys = pd.concat(ids)
    if (
        not keys.is_unique
        or not keys.isin(x.index).all()
        or keys.isna().any()
        or any(len(k) != 1 for v in (m.ua, m.ub) for k in v)
    ):
        raise ValueError("Missing or repeated paired sample")
    a, b, u, v = [x.loc[j.to_numpy()].to_numpy(dtype=float) for j in ids]
    return pd.DataFrame((a - u) - (b - v), index=m.index, columns=x.columns)


def credits(v):
    z = np.asarray(v, dtype=float)
    if not np.isfinite(z).all():
        raise ValueError("Invalid measurement")
    return (z > NORM_EPS) + 0.5 * (np.abs(z) <= NORM_EPS)


def envelope(score, s):
    if not score.index.is_unique or not s.index.is_unique:
        raise ValueError("Duplicate keys")
    post = score.loc[s.a].to_numpy() - score.loc[s.b].to_numpy()
    low = []
    high = []
    for i, r in enumerate(s.itertuples()):
        if not r.any_pre:
            continue
        ua = score.loc[list(r.ua)].to_numpy()
        ub = score.loc[list(r.ub)].to_numpy()
        low.append(post[i] - ua.max(0) + ub.min(0))
        high.append(post[i] - ua.min(0) + ub.max(0))
    low, high = map(np.array, [low, high])
    if len(low) != s.any_pre.sum() or not len(low) or (low > high + 1e-12).any():
        raise ValueError("Invalid bounds")
    return pd.DataFrame(
        {
            "rule": score.columns,
            "n_post": len(post),
            "post_only": credits(post).mean(0),
            "n_bound": len(low),
            "min_match": credits(low).mean(0),
            "max_match": credits(high).mean(0),
            "min_mean": low.mean(0),
            "max_mean": high.mean(0),
        }
    )


def resample(n):
    ids = np.random.default_rng(173).integers(0, n, size=(5000, n))
    return np.eye(n, dtype=float)[ids].mean(axis=1)


def bounds(v):
    return np.quantile(v, [0.025, 0.975], axis=0)


def agreement(d, w, mask):
    if (
        not d.columns.equals(w.index)
        or not mask.index.equals(w.index)
        or not mask.columns.equals(w.columns)
    ):
        raise ValueError("Unmatched scores")
    a = d.to_numpy()
    b = w.to_numpy()
    vals = a @ b
    sim = np.full_like(vals, np.nan)
    group = np.full(w.shape[1], np.nan)
    for j, t in enumerate(w):
        if t.startswith("published "):
            continue
        subset = mask.iloc[:, j].to_numpy()
        x = a[:, subset]
        u = b[subset, j]
        norm = np.linalg.norm(u)
        if norm <= NORM_EPS:
            continue
        x = x - x.mean(1, keepdims=True)
        den = np.linalg.norm(x, axis=1) * norm
        sim[:, j] = np.divide(
            x @ u, den, out=np.full(len(x), np.nan), where=den > NORM_EPS
        )
        xbar = x.mean(0)
        if np.linalg.norm(xbar) > NORM_EPS:
            group[j] = (xbar @ u) / (norm * np.linalg.norm(xbar))
    return (
        pd.DataFrame(vals, index=d.index, columns=w.columns),
        pd.DataFrame(sim, columns=w.columns).mean().to_numpy(),
        group,
    )


def summary(d, w, mask, boot):
    val, cos, group = agreement(d, w, mask)
    win = credits(val)
    success = (win == 1).sum(0)
    untied = (win != 0.5).sum(0)
    intervals = np.array(
        [
            wilson(k, n) if n > 0 else [np.nan, np.nan]
            for k, n in zip(success, untied, strict=True)
        ]
    )
    p = [
        binomtest(k, n).pvalue if n > 0 else np.nan
        for k, n in zip(success, untied, strict=True)
    ]
    lower, upper = bounds(boot @ val.values)
    table = pd.DataFrame(
        {
            "rule": w.columns,
            "n": len(val),
            "positive": success,
            "ties": len(val) - untied,
            "match": win.mean(0),
            "untied_low": intervals[:, 0],
            "untied_high": intervals[:, 1],
            "sign_p": p,
            "mean": val.mean(0).to_numpy(),
            "mean_low": lower,
            "mean_high": upper,
            "individual_cosine": cos,
            "group_cosine": group,
        }
    )
    return table, pd.DataFrame(win, index=d.index, columns=w.columns)


def relative(credit, boot):
    rows = []
    for k, comparators in MARGIN.items():
        difference = credit[[k]].values - credit[comparators].values
        avg = difference.mean(0)
        lo, hi = bounds(boot @ difference)
        for base, point, left, right in zip(comparators, avg, lo, hi, strict=True):
            rows.append(
                {
                    "rule": k,
                    "comparator": base,
                    "delta": point,
                    "low": left,
                    "high": right,
                    "better": point >= 0.1 - 1e-12 and left > 0,
                }
            )
    return pd.DataFrame(rows)


def localized(s, b):
    if (
        not s.columns.equals(b.columns)
        or not s.index.is_unique
        or not b.index.is_unique
    ):
        raise ValueError("Different methods")
    shared = s.index.intersection(b.index)
    if not len(shared):
        raise ValueError("Missing paired tissues")
    sp = s.loc[shared].to_numpy()
    bl = b.loc[shared].to_numpy()
    diff = sp - bl
    left, right = bounds(resample(len(shared)) @ diff)
    return pd.DataFrame(
        {
            "rule": s.columns,
            "n": len(shared),
            "sputum": sp.mean(0),
            "blood": bl.mean(0),
            "delta": diff.mean(0),
            "low": left,
            "high": right,
        }
    )


def loo(d):
    if not d.index.is_unique or len(d) < 3 or not np.isfinite(d.to_numpy()).all():
        raise ValueError("Patient leakage")
    x = d.to_numpy()
    x = x - x.mean(1, keepdims=True)
    out = []
    # Draw training subsets only among the remaining people. All observations from one person stay together.
    for ratio in [0.25, 0.5, 1.0]:
        n = int(np.ceil((len(d) - 1) * ratio))
        score = []
        align = []
        for j, person in enumerate(d.index):
            members = sorted(
                [i for i in range(len(d)) if i != j],
                key=lambda i: sha256(f"173|{d.index[i]}".encode()).digest(),
            )[:n]
            assert j not in members
            u = x[members].mean(0)
            norm = np.linalg.norm(u)
            z = x[j] @ u / norm if norm > NORM_EPS else 0
            score.append(z)
            align.append(
                z / np.linalg.norm(x[j]) if np.linalg.norm(x[j]) > NORM_EPS else np.nan
            )
        out.append(
            {
                "n": len(d),
                "fraction": ratio,
                "train": n,
                "match": credits(score).mean(),
                "mean": np.mean(score),
                "individual_cosine": np.nanmean(align)
                if np.isfinite(align).any()
                else np.nan,
            }
        )
    return pd.DataFrame(out)


def decisions(match, gain, specificity):
    high, mid = DOSES
    sp = match[match.tissue == "Sputum"].set_index(["dose", "rule"])
    rows = []
    for rule in [MODEL, COMBO]:
        a = sp.loc[(high, rule), :]
        b = sp.loc[(mid, rule), :]
        g = gain[(gain.rule == rule) & (gain.tissue == "Sputum") & (gain.dose == high)]
        q = specificity[(specificity.rule == rule) & (specificity.dose == high)]
        if len(g) != len(MARGIN[rule]) or len(q) != 1:
            raise ValueError("Missing comparator")
        detector = (
            a.match >= 0.75 and a.sign_p < 0.05 and a.group_cosine > 0 and b.match > 0.5
        )
        rows.append(
            {
                "rule": rule,
                "high": a.match,
                "mid": b.match,
                "cosine": a.group_cosine,
                "sign_p": a.sign_p,
                "activity": detector,
                "minimum_gain": g.delta.min(),
                "minimum_lower": g.low.min(),
                "added_value": detector and g.better.all(),
                "local_lower": q.low.item(),
                "local": detector and q.low.item() > 0,
            }
        )
    return pd.DataFrame(rows)


def run(a):
    w, mask, _detail, genes = freeze()
    safe, y = load(a.data, w.index)
    projected = y @ w
    total = {}
    cache = {}

    def record(k, res, dose, tissue):
        total.setdefault(k, []).append(res.assign(dose=dose, tissue=tissue))

    def combined(k):
        return pd.concat(total[k], ignore_index=True)

    for dose in DOSES:
        for tissue in TISSUES:
            pair = samples(safe, tissue, dose)
            x = strict(y, pair)
            boot = resample(len(x))
            clinical, win = summary(x, w, mask, boot)
            cache[tissue] = win
            record("paired_rna", clinical, dose, tissue)
            record("gains", relative(win, boot), dose, tissue)
            record("substitutions", envelope(projected, pair), dose, tissue)
            record("other_people", loo(x[genes]), dose, tissue)
            filtered = samples(safe[safe.full], tissue, dose)
            v = strict(y, filtered)
            pd.testing.assert_frame_equal(v, x.loc[v.index])
            record(
                "full_labels", summary(v, w, mask, resample(len(v)))[0], dose, tissue
            )
        total.setdefault("specificity", []).append(
            localized(cache["Sputum"], cache["Blood"]).assign(dose=dose)
        )
    outcome = decisions(
        combined("paired_rna"), combined("gains"), combined("specificity")
    )
    for name in total:
        save(name + ".csv", combined(name), a.write)
    save("decision.csv", outcome, a.write)
    print(outcome.to_string(index=False))
    subset = combined("paired_rna")
    print(
        subset[subset.rule.isin([MODEL, CONSENSUS, COMBO, KNOWN])][
            ["dose", "tissue", "rule", "positive", "n", "group_cosine"]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("data", type=Path)
    p.add_argument("--write", action="store_true")
    run(p.parse_args())

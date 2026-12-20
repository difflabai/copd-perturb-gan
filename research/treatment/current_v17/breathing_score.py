"""Fixed-direction inference, stratified permutations and sensitivity checks, all at pool level."""

import argparse
from itertools import combinations, permutations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata
from sklearn.metrics import roc_auc_score

import breathing_data as data
from breathing_predict import (
    AT,
    CLASSES,
    COMP,
    DIRECT,
    METHODS,
    MODEL,
    RUNS,
    SOURCES,
    directions,
    lock,
    save,
)

FEMALE = "F"
MALE = "M"
SEXES = (FEMALE, MALE)
EPS = 1e-11
BASES = (DIRECT, COMP)


def centered(x):
    v = x - np.mean(x, axis=0)
    n = np.linalg.norm(v, axis=0)
    if (n < 1e-12).any() or not np.isfinite(n).all():
        raise ValueError("Constant or invalid ranks")
    return v / n


def ranks(x):
    return centered(rankdata(x, axis=0, method="average"))


def blocks(sex):
    if set(sex) != set(SEXES):
        raise ValueError("Both strata required")
    return [np.flatnonzero(sex == s) for s in SEXES]


def spearman(scores, outcome, sex):
    return np.stack([ranks(outcome[j]) @ ranks(scores[j]) for j in blocks(sex)])


def permutations_by_sex(scores, outcome, sex):
    parts = []
    for j in blocks(sex):
        if len(j) != 5:
            raise ValueError("Exactly five pools per sex")
        q = ranks(outcome[j])
        orders = np.asarray(list(permutations(q)))
        parts.append(orders @ ranks(scores[j]))
    grid = (parts[0][:, None, :] + parts[1][None, :, :]) / 2.0
    return grid.reshape(-1, scores.shape[1])


def adjust(x, y, sex, age, pack):
    z = np.column_stack([y, age, pack, x])
    # Center (not scale) each column of ranks within sex. The block
    # intercepts have been projected out of both exposure and outcome.
    raw = np.empty(z.shape, dtype=float)
    for ix in blocks(sex):
        v = rankdata(z[ix], axis=0)
        raw[ix] = v - v.mean(0)
    nuisance = raw[:, 1:3]
    terms = raw[:, [0, *range(3, raw.shape[1])]]
    if np.linalg.matrix_rank(nuisance) != 2:
        raise ValueError("Age and smoking rank design is singular")
    residual = centered(
        terms - nuisance @ np.linalg.lstsq(nuisance, terms, rcond=None)[0]
    )
    return residual[:, 0] @ residual[:, 1:]


def project(fields, parts):
    np.testing.assert_array_equal(fields["genes"], parts["genes"])
    axes = directions(fields, fields["genes"])
    scores = {}
    for state in CLASSES:
        for (source, method), axis in axes.items():
            if not np.isclose(axis.mean(), 0, atol=1.0e-10) or not np.isclose(
                np.linalg.norm(axis), 1
            ):
                raise ValueError("Unscaled gene vector")
            scores[state, source, method] = np.stack(
                [parts[f"{state}_{kind}"] @ axis for kind in data.TYPES]
            )
    return scores


def evaluate(scores, parts):
    names = list(scores)
    if set(names) != {(k, s, m) for k in CLASSES for s in SOURCES for m in METHODS}:
        raise ValueError("Unequal comparisons")
    x, log, equal = np.stack(list(scores.values()), axis=2)
    sex = parts["sex"]
    y = -parts[data.FEV]
    if (
        x.shape != (10, len(names))
        or any(v.shape != (10,) for v in [sex, y])
        or not np.isfinite(x).all()
    ):
        raise ValueError("Invalid pools")
    age = parts[data.AGE]
    pack = parts[data.PACK]
    result = spearman(x, y, sex)
    r = result.mean(axis=0)
    scramble = permutations_by_sex(x, y, sex)
    if scramble.shape != (14400, len(names)):
        raise ValueError("Incomplete reference distribution")
    np.testing.assert_allclose(scramble[0], r, atol=EPS)
    matched = [names.index((k, k, MODEL)) for k in CLASSES]
    max_null = scramble[:, matched].max(axis=1)
    deleted = []
    for n in range(len(x)):
        keep = np.arange(len(x)) != n
        deleted.append(spearman(x[keep], y[keep], sex[keep]).mean(axis=0))
    dropped = np.stack(deleted)
    summary = {
        "mean_rho": r,
        "female": result[0],
        "male": result[1],
        "pools": np.repeat(len(y), len(r)),
        "permutations": np.repeat(len(scramble), len(r)),
        "at_least": (scramble >= r - EPS).sum(0),
        "fraction": (scramble >= r - EPS).mean(0),
        "omit_min": dropped.min(0),
        "omit_max": dropped.max(0),
        "unstratified": ranks(y) @ ranks(x),
        "log": spearman(log, y, sex).mean(0),
        "equal_sample": spearman(equal, y, sex).mean(0),
        "ratio": spearman(x, -parts[data.RATIO], sex).mean(0),
        "age": spearman(x, age, sex).mean(0),
        "pack_years": spearman(x, pack, sex).mean(0),
        "adjusted": adjust(x, y, sex, age, pack),
    }
    rows = []
    improvements = []
    for j, (state, source, method) in enumerate(names):
        row = {"tissue": state, "trained_on": source, "method": method}
        rows.append(
            dict(
                **row,
                **{k: v[j] for k, v in summary.items()},
                family_fraction=np.mean(max_null >= r[j] - EPS)
                if j in matched
                else np.nan,
            )
        )
        if method != MODEL:
            continue
        for ref in BASES:
            i = names.index((state, source, ref))
            gain = r[j] - r[i]
            seed_gaps = [r[names.index((state, source, m))] - r[i] for m in RUNS]
            changes = dropped[:, j] - dropped[:, i]
            improvements.append(
                dict(
                    **row,
                    reference=ref,
                    gain=gain,
                    omit_min=changes.min(),
                    omit_max=changes.max(),
                    worst_seed=min(seed_gaps),
                    permuted_difference_fraction=np.mean(
                        scramble[:, j] - scramble[:, i] >= gain - EPS
                    ),
                )
            )
    return pd.DataFrame(rows), pd.DataFrame(improvements)


def decision(summary, diffs):
    decisions = []
    for tissue in CLASSES:
        t = (summary.tissue == tissue) & (summary.trained_on == tissue)
        q = summary[t & summary.method.eq(MODEL)]
        comp = diffs[diffs.tissue.eq(tissue) & diffs.trained_on.eq(tissue)]
        if len(q) != 1 or len(comp) != 2 or set(comp.reference) != set(BASES):
            raise ValueError("Incomplete matched comparison")
        m = q.iloc[0]
        checks = {
            "both_sexes": min(m.female, m.male) > EPS,
            "positive_reference": m.fraction <= 0.05,
            "family_if_secondary": tissue == AT or m.family_fraction <= 0.05,
            "every_omission": m.omit_min > EPS,
            "both_summaries": min(m.log, m.equal_sample) > EPS,
            "after_adjustment": m.adjusted > EPS,
        }
        stable = all(checks.values())
        margin = comp.gain.ge(0.10 - EPS).all()
        omit = comp.omit_min.gt(EPS).all()
        seeds = comp.worst_seed.gt(EPS).all()
        decisions.append(
            dict(
                tissue=tissue,
                **checks,
                signal=stable,
                margin=margin,
                omissions_beat_both=omit,
                seeds_beat_both=seeds,
                prefer_model=stable and margin and omit and seeds,
            )
        )
    return pd.DataFrame(decisions)


def sorted_test(fields, archive):
    genes, x, case = data.sorted_cells(archive)
    axes = directions(fields, genes)
    possible = np.array([np.isin(np.arange(6), i) for i in combinations(range(6), 3)])
    if len(possible) != 20 or not np.array_equal(possible[0], case):
        raise ValueError("Unexpected assignments")
    rows = []
    for (source, method), axis in axes.items():
        score = x @ axis
        auc = np.array([roc_auc_score(y, score) for y in possible])
        rows.append(
            {
                "trained_on": source,
                "method": method,
                "genes": len(genes),
                "cases": sum(case),
                "controls": sum(1 - case),
                "concordant_of_9": auc[0] * 9,
                "auc": auc[0],
                "assignments": len(auc),
                "at_least": int((auc >= auc[0] - EPS).sum()),
            }
        )
    return pd.DataFrame(rows)


def score(parts, archive):
    fields = lock()
    summary, improvements = evaluate(project(fields, parts), parts)
    return {
        "correlations.csv": summary,
        "advantages.csv": improvements,
        "decisions.csv": decision(summary, improvements),
        "sorted.csv": sorted_test(fields, archive),
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive", type=Path)
    cli.add_argument("cache", type=Path)
    cli.add_argument("--check", action="store_true")
    a = cli.parse_args()
    results = score(data.cached(a.cache), a.archive)
    for k, t in results.items():
        save(k, t, a.check)
    print(results["decisions.csv"].to_string(index=False))

"""Score locked whole-lung forecasts without exporting individual participants."""

import argparse
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist
from scipy.stats import rankdata

import lung_data as ld
import lung_fit as lf
from diagnose import centers, empirical, measure, mix, norm
from reconstruct import coefficient
from score_v21 import gap, labelled
from v17 import HERE, SEEDS, STEPS

REPS = 2000
FINAL = STEPS[-1]
EMP = "empirical"
POOL = "pooled"
DIRECT = "direct"
GROUPS = (ld.STUDY, ld.FIRST, ld.SECOND, ld.FIRST + "-severe", ld.SECOND + "-severe")
ERRORS = ("energy", "contrast_error")
COS = "contrast_cosine"
MSE = ("gene_mse", "target_mse")
TARGETS = HERE.parent / "trial_effects" / "genes.csv"
PRIMARY = lf.PRIMARY
RESULT = ld.ROOT / "results"


def metrics(x, w, prediction):
    """Exact paired bootstrap using linearity of donor-weighted expectations."""
    if (
        not np.isfinite(x).all()
        or w.shape[2] != len(x)
        or w.shape[0] != 2
        or not np.allclose(w.sum(axis=2), 1)
        or (w < 0).any()
        or not np.isfinite(w).all()
    ):
        raise ValueError("Invalid samples")
    observed = (w[1] - w[0]) @ x
    size = np.linalg.norm(observed, axis=1)
    est = centers(prediction)
    delta = est[1] - est[0]
    den = np.linalg.norm(delta)
    result = {
        "contrast_error": np.linalg.norm(observed - delta, axis=1),
        "contrast_cosine": np.divide(
            observed @ delta,
            size * den,
            out=np.full(len(size), np.nan),
            where=(size > 1e-12) & (den > 1e-10),
        ),
    }
    score = []
    for k, (z, mass) in enumerate(prediction):
        if not np.isclose(mass.sum(), 1.0) or (mass < 0).any():
            raise ValueError("Invalid prediction weights")
        score.append(w[k] @ (cdist(x, z) @ mass) - 0.5 * (mass @ cdist(z, z) @ mass))
    result["energy"] = np.mean(score, axis=0)
    # Use the established implementation independently on the observed donors.
    truth = [(x, w[k, 0]) for k in (0, 1)]
    expected = measure(truth, prediction)
    for key, v in result.items():
        np.testing.assert_allclose(
            v[0], expected[key], atol=2e-12, rtol=0, equal_nan=True
        )
    return result


def interval(v):
    if np.isnan(v).all():
        return {"value": np.nan, "lo": np.nan, "hi": np.nan, "draws": 0}
    if not np.isfinite(v).all() or len(v) != REPS + 1:
        raise ValueError("Incomplete external resampling")
    a, b = np.quantile(v[1:], [0.025, 0.975])
    return {"value": v[0], "lo": a, "hi": b, "draws": REPS}


def report(v):
    if len(v) == 1:
        return {"value": v[0], "lo": np.nan, "hi": np.nan, "draws": 0}
    return interval(v)


def sample(y, external):
    """First row is the study. Resample whole people within diagnosis."""
    if set(y) != {0, 1}:
        raise ValueError("Need both groups")
    gen = np.random.default_rng(ld.SEED)
    arrays = []
    for k in [0, 1]:
        take = np.flatnonzero(y == k)
        b = gen.choice(take, size=(REPS if external else 0, len(take)), replace=True)
        arrays.append(np.vstack([take, b]))
    return arrays


def weights(y, external):
    stacks = []
    for ids in sample(y, external):
        w = np.zeros((len(ids), len(y)))
        np.add.at(w, (np.arange(len(w))[:, None], ids), 1 / ids.shape[1])
        stacks.append(w)
    return np.stack(stacks)


def model(sp, methods):
    yield (
        EMP,
        0,
        0,
        empirical(sp.coord[sp.train], sp.labels[sp.train], sp.donor[sp.train]),
    )
    ref = empirical(sp.coord[sp.train], sp.labels[sp.train], sp.donor[sp.train])
    yield POOL, 0, 0, [mix(ref)] * 2
    for method in methods:
        for seed in SEEDS:
            with np.load(lf.path(method, sp.name, seed), allow_pickle=False) as t:
                if (
                    t["training_sha256"].item() != sp.signature()
                    or t["seed"].item() != seed
                ):
                    raise ValueError("Training provenance changed")
                for n in STEPS:
                    yield method, n, seed, labelled(t[f"support_{n}"])


def subset(record, severe=False):
    if not severe:
        return np.arange(len(record["label"]))
    return np.flatnonzero((record["label"] == 0) | np.isin(record["stage"], [3, 4]))


def gene_error(x, w):
    """Calculate the same gene-average squared error without copying 2,001 full arrays."""
    u = w[1] - w[0]
    gram = x @ x.T
    squared = np.sum((u @ gram) * u, axis=1)
    observed = u[0] @ x

    def evaluate(v):
        if v.shape != observed.shape or not np.isfinite(v).all():
            raise ValueError("Invalid gene contrast")
        e = (squared - 2 * u @ (x @ v) + v @ v) / len(v)
        np.testing.assert_allclose(
            e[0], np.mean((observed - v) ** 2), rtol=1e-10, atol=2e-14
        )
        if (e < -1e-12).any():
            raise ValueError("Invalid variance")
        return np.maximum(0, e)

    return evaluate


def project(folder, method_list):
    """Use training-only gene reconstruction for both clinical and drug checks."""
    t = ld.cache(folder, ld.STUDY)
    for fold in ld.FOLDS:
        sp, cols, mean = ld.training(folder, fold)
        if not np.array_equal(t["label"], sp.labels) or not np.array_equal(
            t["genes"][cols], sp.genes
        ):
            raise ValueError("Mismatched label or probe")
        np.testing.assert_array_equal(
            sp.coord, ld.transform(sp, mean, t["x"][:, cols]).astype("float32")
        )
        pred = {(m, n, s): p for m, n, s, p in model(sp, method_list)}
        axes = {k: gap(p) for k, p in pred.items()}
        beta = coefficient(sp.coord[sp.train], t["x"][sp.train])
        train = t["x"][sp.train]
        labels = sp.labels[sp.train]
        direct = train[labels == 1].mean(axis=0) - train[labels == 0].mean(axis=0)
        genes = {(DIRECT, 0): direct}
        for m, n in sorted({k[:2] for k in axes}):
            keys = SEEDS if n else [0]
            v = np.mean([axes[m, n, s] for s in keys], axis=0)
            genes[m, n] = v @ beta
        np.testing.assert_allclose(genes[POOL, 0], 0, atol=1e-13)
        yield sp, cols, mean, pred, genes


def check_data(folder):
    cohorts = {src: ld.cache(folder, src) for src in ld.COHORTS}
    genes = cohorts[ld.STUDY]["genes"]
    for data in cohorts.values():
        if not np.array_equal(data["genes"], genes) or not np.isfinite(data["x"]).all():
            raise ValueError("Unmatched panels")
    t = pd.read_csv(TARGETS)
    which = np.isin(genes, t.gene.unique())
    if which.sum() != 13 or len(t.gene.unique()) != 21:
        raise ValueError("Different gene panel")
    return cohorts, which


def collect(folder, methods):
    cohorts, target = check_data(folder)
    raw = defaultdict(dict)
    per_seed = []
    expression = defaultdict(dict)
    scores = defaultdict(dict)
    for sp, cols, mean, pred, genes in project(folder, methods):
        fold = sp.name
        for group in GROUPS:
            source = group.split("-")[0]
            ext = source != ld.STUDY
            t = cohorts[source]
            ids = subset(t, source != group) if ext else sp.test
            x = t["x"][ids]
            y = t["label"][ids]
            z = (
                ld.transform(sp, mean, x[:, cols])
                if ext
                else sp.coord[ids].astype(float)
            )
            w = weights(y, ext)
            losses = {
                k: gene_error(v, w) for k, v in zip(MSE, [x, x[:, target]], strict=True)
            }
            for (m, n, s), p in pred.items():
                for metric, v in metrics(z, w, p).items():
                    per_seed.append(
                        {
                            "group": group,
                            "fold": fold,
                            "method": m,
                            "step": n,
                            "seed": s,
                            "metric": metric,
                            "value": v[0],
                        }
                    )
                    key = group, m, n, metric
                    raw[key].setdefault(fold, {})[s] = v
                if m != POOL and n in {0, FINAL}:
                    scores[group, m].setdefault(fold, {})[s] = (ids, z @ norm(gap(p)))
            for (m, n), v in genes.items():
                for metric, prediction in zip(MSE, [v, v[target]], strict=True):
                    expression[group, m, n, metric][fold] = losses[metric](prediction)
    for (group, m, n, k), folds in raw.items():
        for fold, seeds in folds.items():
            if set(seeds) != (set(SEEDS) if n else {0}):
                raise ValueError("Incomplete fits")
            expression[group, m, n, k][fold] = np.mean(list(seeds.values()), axis=0)
    return expression, scores, pd.DataFrame(per_seed), cohorts


def correlation(x, y):
    a = x - x.mean(axis=1, keepdims=True)
    b = y - y.mean(axis=1, keepdims=True)
    d = np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1)
    if (d < 1e-10).any():
        raise ValueError("Constant ranked outcome")
    return (a * b).sum(axis=1) / d


def clinical(scores, t, ids, external, cases):
    valid = np.isfinite(t["fev"][ids])
    use = valid & ((t["label"][ids] == 1) if cases else True)
    if not np.isfinite(scores).all():
        raise ValueError("Missing score")
    # Draw on the full panel and then omit the same people who lack FEV1.
    groups = sample(t["label"][ids], external)
    resampled = groups[1] if cases else np.hstack(groups)
    good = use[resampled]
    if good.sum(axis=1).min() < 10:
        raise ValueError("Insufficient lung function data")
    keys = ["age", "male"]
    if not external:
        keys.append("pack")
    controls = np.column_stack([np.ones(len(ids)), *[t[k][ids] for k in keys]])
    x = controls[resampled] * good[:, :, None]
    values = np.stack([scores, -t["fev"][ids]], axis=-1)
    r = rankdata(
        np.where(good[:, :, None], values[resampled], np.nan), axis=1, nan_policy="omit"
    )
    centered = np.nan_to_num(r - np.nanmean(r, axis=1, keepdims=True))
    beta = np.linalg.pinv(x) @ centered
    residual = centered - x @ beta
    # The padding after centering is zero for every variable.
    a, b = (
        correlation(centered[:, :, 0], centered[:, :, 1]),
        correlation(residual[:, :, 0], residual[:, :, 1]),
    )
    selected = rankdata(values[use], axis=0)
    err = (
        selected
        - controls[use] @ np.linalg.lstsq(controls[use], selected, rcond=None)[0]
    )
    for out, source in ((a, selected), (b, err)):
        np.testing.assert_allclose(
            out[0], np.corrcoef(source.T)[0, 1], rtol=0, atol=2e-12
        )
    return int(use.sum()), a, b


def clinical_summary(scores, data):
    rows = []
    for (group, m), folds in scores.items():
        t = data[group.split("-")[0]]
        external = group != ld.STUDY
        sums = np.zeros_like(t["age"])
        count = np.zeros(len(sums))
        if set(folds) != set(ld.FOLDS):
            raise ValueError("Missing projections")
        for forecasts in folds.values():
            if set(forecasts) != (set(SEEDS) if m != EMP else {0}):
                raise ValueError("Incomplete seeds")
            for ids, v in forecasts.values():
                sums[ids] += v / len(forecasts)
                count[ids] += 1 / len(forecasts)
        selected = subset(t, group.endswith("-severe"))
        expected = np.zeros_like(count)
        expected[selected] = len(folds) if external else 1
        np.testing.assert_array_equal(expected, count)
        for cases in [False, True]:
            people, raw, adjusted = clinical(
                sums[selected] / count[selected], t, selected, external, cases
            )
            for adjust, r in enumerate([raw, adjusted]):
                rows.append(
                    dict(
                        group=group,
                        method=m,
                        cases=cases,
                        adjusted=bool(adjust),
                        n=people,
                        **report(r),
                    )
                )
    return pd.DataFrame(rows)


def summarize(records, methods, clinical_results):
    rows = []
    contrasts = []
    decisions = []
    averages = {}
    for key, folds in records.items():
        if set(folds) != set(ld.FOLDS):
            raise ValueError("Missing folds")
        group, m, n, k = key
        v = np.mean(list(folds.values()), axis=0)
        averages[key] = v
        rows.append(dict(group=group, method=m, step=n, metric=k, **report(v)))
    for m in methods:
        checks = {}
        for group in GROUPS:
            v = averages[group, m, FINAL, COS]
            checks[group + "_direction"] = v[0] > 0
            if group == ld.FIRST:
                checks["direction_limit"] = interval(v)["lo"] > 0
            tests = [(k, base) for k in ERRORS for base in (EMP, POOL)]
            tests.extend((k, base) for k in MSE for base in (EMP, POOL, DIRECT))
            for k, base in tests:
                left = group, base, 0, k
                right = group, m, FINAL, k
                diff = averages[left] - averages[right]
                wins = sum(
                    int(records[left][f][0] > records[right][f][0]) for f in ld.FOLDS
                )
                contrasts.append(
                    dict(
                        group=group,
                        method=m,
                        reference=base,
                        metric=k,
                        folds_better=wins,
                        **report(diff),
                    )
                )
                if group.endswith("-severe") or k == MSE[0]:
                    continue
                passed = diff[0] > 0
                if group == ld.STUDY and k in ERRORS:
                    passed &= wins >= 2
                if group == ld.FIRST and base == EMP and k in ERRORS:
                    passed &= interval(diff)["lo"] > 0
                checks[group + "_" + k + "_" + base] = passed
        for g in ld.EXTERNAL:
            r = clinical_results
            q = r[r.method.eq(m) & r.group.eq(g) & r.cases & r.adjusted]
            checks[g + "_fev"] = q.value.item() > 0 and (
                g != ld.FIRST or q.lo.item() > 0
            )
        decisions.append(dict(method=m, passed=all(checks.values()), **checks))
    return pd.DataFrame(rows), pd.DataFrame(contrasts), pd.DataFrame(decisions)


def publish(name, t, check):
    ld.save(
        RESULT / (name + ".csv"),
        t.to_csv(index=False, float_format="%.17g", lineterminator="\n").encode(),
        check,
    )


def run(folder, check):
    methods = lf.lock()
    if methods != lf.ARMS:
        raise ValueError("Report failed fits first")
    records, scores, indiv, cohorts = collect(folder, methods)
    fev = clinical_summary(scores, cohorts)
    summary, comparisons, checks = summarize(records, methods, fev)
    for name, t in [
        ("checkpoints", indiv),
        ("summary", summary),
        ("contrasts", comparisons),
        ("clinical", fev),
        ("decision", checks),
    ]:
        publish(name, t, check)
    print(
        len(indiv),
        "estimates across seeds, folds and checkpoints.",
        len(fev),
        "breathing checks.",
    )
    print(checks[["method", "passed"]].to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    run(a.folder, a.check)

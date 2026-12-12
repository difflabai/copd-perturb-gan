"""Test fixed airway directions against cessation and disease within exposure strata."""

import argparse
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from smoke_inputs import (
    AXES,
    POSITIVE,
    WEEKS,
    directions,
    load_data,
    save,
    training_smoke,
)

N = 5000
SEED = 731
CONTROL = "bronchial_smoke"
MODES = ["landmarks", "transcriptome"]
MARKERS = ["smoke_panel", "CYP1B1"]
MAIN = "landmarks_separate"
DISEASE = ["copd_among_former", "copd_among_current"]
EXPOSURE = "current_vs_former"


def unit(w, center=True):
    z = np.asarray(w, dtype=float)
    if center:
        z = z - z.mean()
    a = np.linalg.norm(z)
    if a < 1e-12 or not np.isfinite(a):
        raise ValueError("Constant or null contrast")
    return z / a


def axes(x, smoke, full, land):
    if not x.columns.is_unique or not smoke.index.is_unique or not full.index.is_unique:
        raise ValueError("Duplicate gene")
    vectors = {}
    controls = x.columns.intersection(POSITIVE)
    if len(controls) < 3 or "CYP1B1" not in controls:
        raise ValueError("Insufficient control genes")
    for name, genes in zip(MODES, [land, full.index], strict=True):
        shared = genes.intersection(x.columns)
        for method in AXES:
            vectors[name + "_" + method] = pd.Series(
                unit(full.loc[shared, method]), index=shared
            )
        use = shared.intersection(smoke.index)
        vectors[name + "_" + CONTROL] = pd.Series(unit(smoke.loc[use]), index=use)
    for name, g in zip(MARKERS, [controls, ["CYP1B1"]], strict=True):
        vectors[name] = pd.Series(unit(np.ones(len(g)), False), index=g)
    return vectors


def project(x, vectors):
    return pd.DataFrame(
        {name: x[v.index] @ v for name, v in vectors.items()}, index=x.index
    )


def pvalue(diff):
    x = np.asarray(diff, float)
    if not 1 <= len(x) <= 12 or not np.isfinite(x).all():
        raise ValueError("Exact paired test required")
    patterns = np.array(list(product((-1, 1), repeat=len(x))))
    return (np.abs(patterns @ x) >= abs(x.sum()) - 1e-12).mean()


def paired(m, x, key):
    if (
        not x.index.equals(m.index)
        or m.duplicated(["id", "week"]).any()
        or not m.index.is_unique
    ):
        raise ValueError("Repeated or misaligned visit")
    f = x.copy()
    f.index = pd.MultiIndex.from_arrays([m.id, m.week], names=["id", "week"])
    f = f.sort_index()
    baseline = f.xs(0, level="week")
    rest = f[f.index.get_level_values("week") > 0]
    if not set(baseline.index) == set(rest.index.get_level_values("id")):
        raise ValueError("Incomplete pairs")
    if key == "average":
        after = rest.groupby("id").mean()
    elif key == "complete":
        count = rest.groupby("id").size()
        after = rest.groupby("id").mean().loc[count.eq(len(WEEKS) - 1)]
    elif key == "first":
        after = rest.groupby("id").first()
    elif key == "last":
        after = rest.groupby("id").last()
    else:
        after = rest.xs(int(key), level="week")
    result = after - baseline.loc[after.index]
    if not np.isfinite(result.values).all() or result.empty:
        raise ValueError("Missing comparisons")
    return result


def paired_summary(m, x, weights, n=N):
    z = project(x, weights)
    records = []
    for key in ["average", "first", "last", "complete", *WEEKS[1:]]:
        delta = paired(m, z, key)
        gene = paired(m, x, key).mean(axis=0)
        rin = paired(m, m[["rin"]], key)
        rng = np.random.default_rng(SEED)
        sample = rng.integers(0, len(delta), size=(n, len(delta)))
        for name, d in delta.items():
            v = weights[name]
            values = d.to_numpy()
            b = values[sample].mean(axis=1)
            l, h = np.quantile(b, [0.025, 0.975])
            r = rin.loc[d.index, "rin"].to_numpy()
            design = np.column_stack([np.ones(len(d)), r])
            coefficient = (
                np.linalg.lstsq(design, values, rcond=None)[0][0]
                if np.ptp(r) > 1e-10
                else np.nan
            )
            alignment = unit(gene.loc[v.index], center=name not in MARKERS) @ v.values
            records.append(
                {
                    "visit": key,
                    "method": name,
                    "genes": len(v),
                    "people": len(d),
                    "decrease": (d < 0).sum(),
                    "increase": (d > 0).sum(),
                    "mean": d.mean(),
                    "median": d.median(),
                    "mean_low": l,
                    "mean_high": h,
                    "standardized": d.mean() / d.std(ddof=1)
                    if d.std(ddof=1) > 0
                    else np.nan,
                    "p": pvalue(values),
                    "cosine": alignment,
                    "rin_mean": r.mean(),
                    "rin_adjusted": coefficient,
                }
            )
    return pd.DataFrame(records)


def counts(n, reps, rng):
    # This is a whole-person bootstrap. All methods see identical resamples.
    return rng.multinomial(n, np.ones(n) / n, size=reps) / n


def ordering(a, b, ra, rb):
    comparison = a[:, None] - b[None, :]
    wins = 1.0 * (comparison > 0) + 0.5 * (comparison == 0)
    return wins.mean(), np.sum((ra @ wins) * rb, axis=1)


def adjusted(y, active, nuisance):
    z = np.column_stack([np.ones(len(active)), active, nuisance])
    if len(y) != len(active) or not np.isfinite(z).all():
        raise ValueError("Incomplete covariates")
    if np.linalg.matrix_rank(z) <= np.linalg.matrix_rank(
        z[:, [i for i in range(z.shape[1]) if i != 1]]
    ):
        return np.nan
    return np.linalg.lstsq(z, y, rcond=None)[0][1]


def covariates(m):
    pack = m.pack_years
    return np.column_stack(
        [m.age, m.male, pack.fillna(pack.median()), pack.isna().astype(float), m.asthma]
    )


def pairs(m, study):
    if study == "bronchial":
        for a, b in [("current", "former"), ("current", "never"), ("former", "never")]:
            left = m.status.eq(a)
            right = m.status.eq(b)
            cov = m[["age", "pack"] if b == "former" else ["age"]].to_numpy()
            yield a + "_vs_" + b, left, right, cov, True
    elif study == "copd":
        cov = covariates(m)
        for k, label in enumerate(DISEASE):
            use = m.current.eq(k)
            yield label, use & m.copd.eq(1), use & m.copd.eq(0), cov, False
        for k, label in enumerate(["current_without_copd", "current_with_copd"]):
            use = m.copd.eq(k)
            yield label, use & m.current.eq(1), use & m.current.eq(0), cov, k == 1
    else:
        raise ValueError(study)


def comparisons(m, x, weights, study, n=N, custom=None):
    if not m.index.equals(x.index) or not x.index.is_unique:
        raise ValueError("Participant order")
    z = project(x, weights)
    rows = []
    gains = []
    groups = pairs(m, study) if custom is None else custom
    for label, left, right, cov, eligible in groups:
        i = left.to_numpy()
        j = right.to_numpy()
        ix = i | j
        if min(i.sum(), j.sum()) < 2 or (i & j).any():
            raise ValueError("Insufficient or shared cases")
        rng = np.random.default_rng(SEED)
        ra = counts(i.sum(), n, rng)
        rb = counts(j.sum(), n, rng)
        runs = {}
        scores = {}
        for name, col in z.items():
            if not eligible and name.endswith(CONTROL):
                continue
            a = col.to_numpy()[i]
            b = col.to_numpy()[j]
            d = ra @ a - rb @ b
            auc, t = ordering(a, b, ra, rb)
            runs[name] = t
            scores[name] = auc
            y = col.to_numpy()[ix]
            diff = adjusted(y, i[ix], cov[ix])
            age = adjusted(y, i[ix], cov[ix, :1])
            l, h = np.quantile(t, [0.025, 0.975])
            dl, dh = np.quantile(d, [0.025, 0.975])
            rows.append(
                {
                    "comparison": label,
                    "method": name,
                    "genes": len(weights[name]),
                    "first": len(a),
                    "second": len(b),
                    "mean_difference": a.mean() - b.mean(),
                    "diff_low": dl,
                    "diff_high": dh,
                    "adjust_age": age,
                    "adjust_all": diff,
                    "auc": auc,
                    "low": l,
                    "high": h,
                }
            )
        for name, v in runs.items():
            if name == MAIN:
                continue
            l, h = np.quantile(runs[MAIN] - v, [0.025, 0.975])
            d = scores[MAIN] - scores[name]
            gains.append(
                {
                    "comparison": label,
                    "baseline": name,
                    "gain": d,
                    "low": l,
                    "high": h,
                    "clear": bool(d >= 0.05 and l > 0),
                }
            )
    return pd.DataFrame(rows), pd.DataFrame(gains)


def decision(changes, contrasts, gains):
    primary = changes.loc[changes.visit.eq("average")].set_index(
        "method", verify_integrity=True
    )
    q = contrasts.set_index(["comparison", "method"], verify_integrity=True)
    result = []
    for name, row in primary.iterrows():
        e = q.loc[(EXPOSURE, name)]
        recent = (
            row.decrease >= 7
            and row.mean_high < 0
            and row.p <= 0.05
            and e.auc >= 0.7
            and e.low > 0.5
        )
        if name.endswith(CONTROL):
            stable = None
        else:
            checks = [q.loc[(k, name)] for k in DISEASE]
            stable = all(
                r.auc >= 0.65 and r.low > 0.5 and r.adjust_all > 0 for r in checks
            )
        advance = None
        if name == MAIN:
            g = gains.set_index(["comparison", "baseline"], verify_integrity=True)
            advance = (
                all(
                    g.loc[(k, "landmarks_" + base), "clear"]
                    for k in [EXPOSURE, *DISEASE]
                    for base in ["direct", "empirical"]
                )
                and stable
                and recent
            )
        result.append(
            {
                "method": name,
                "recent_exposure": bool(recent),
                "disease": stable,
                "prefer_separate": advance,
            }
        )
    return pd.DataFrame(result)


def months(m, x, w, n=N):
    use = m.status.eq("former")
    z = project(x, w)[use]
    elapsed = m.loc[use, "months"].to_numpy()
    rng = np.random.default_rng(SEED)
    take = rng.integers(len(z), size=(n, len(z)))
    from scipy.stats import rankdata

    def scale(a):
        v = rankdata(a, axis=1)
        v -= v.mean(axis=1, keepdims=True)
        return v / np.linalg.norm(v, axis=1, keepdims=True)

    a = scale(elapsed[take])
    rows = []
    for k, col in z.items():
        b = scale(col.to_numpy()[take])
        l, h = np.nanquantile((a * b).sum(axis=1), [0.025, 0.975])
        rows.append(
            {
                "method": k,
                "former": len(z),
                "rho": spearmanr(elapsed, col).statistic,
                "low": l,
                "high": h,
            }
        )
    return pd.DataFrame(rows)


def clinical(data):
    result = []
    for key, (m, x) in data.items():
        if key == "nasal":
            strata = m.week
        elif key == "bronchial":
            strata = m.status
        else:
            strata = (
                m.copd.map({1: "COPD", 0: "no COPD"})
                + " "
                + m.current.map({0: "former", 1: "current"})
            )
        for label, group in m.groupby(strata):
            r = {
                "study": key,
                "group": label,
                "people": len(group),
                "genes": len(x.columns),
            }
            for name in ["age", "rin", "pack", "pack_years", "months", "fev1_pct"]:
                if name in m:
                    field = "pack" if name == "pack_years" else name
                    r[field + "_median"] = (
                        group[name].median() if group[name].notna().any() else np.nan
                    )
                    r[field + "_known"] = group[name].notna().sum()
            result.append(r)
    return pd.DataFrame(result)


def run(data, write):
    full, land = directions()
    d = load_data(data)
    c, s = d["copd"]
    smoke = training_smoke(s, c)
    weights = {k: axes(x, smoke, full, land) for k, (_, x) in d.items()}
    p = paired_summary(*d["nasal"], weights["nasal"])
    groups = ["bronchial", "copd"]
    v, g = [
        pd.concat(parts, ignore_index=True)
        for parts in zip(
            *(comparisons(*d[key], weights[key], key) for key in groups), strict=True
        )
    ]
    time = months(*d["bronchial"], weights["bronchial"])
    dec = decision(p, v, g)
    for name, frame in [
        ("cohorts", clinical(d)),
        ("visits", p),
        ("contrasts", v),
        ("gain", g),
        ("elapsed", time),
        ("support", dec),
    ]:
        save(name + ".csv", frame, write)
    print(p.loc[p.visit.eq("average")].round(4).to_string(index=False))
    print(
        v[
            v.method.isin(
                [MAIN, *MARKERS, "landmarks_direct", "landmarks_bronchial_smoke"]
            )
        ]
        .round(4)
        .to_string(index=False)
    )
    print(dec.to_string(index=False))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("data", type=Path)
    cli.add_argument("--write", action="store_true")
    cfg = cli.parse_args()
    run(cfg.data, cfg.write)

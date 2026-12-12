"""Score frozen forecasts. Whole-family resampling conditions on the fitted ranks."""

from itertools import combinations

import numpy as np
import pandas as pd

from choices import ROUND, options
from kernels import METHODS, SEED
from panels import OUTCOMES, Study, target
from profiles import write_or_check


def observed(s):
    t = s.table.loc[s.test, ["number", "key"]].copy()
    features = OUTCOMES[s.disease]
    t[["seen_" + f for f in features]] = s.y[s.test]
    t["target"] = target(s.disease, s.y[s.test])[0]
    if s.disease == "copd":
        t["label"] = (t.target > 1.96).astype(float)
    elif s.disease == "alz":
        z = pd.read_csv(s.folder.parent / "glia/confirmation.csv").set_index("code")
        fields = ["confirmed", "neurons", "interaction", "n_pass", "available"]
        assert t.number.isin(z.index).all()
        t[fields] = z.loc[t.number, fields].to_numpy()
        t["label"] = t.confirmed.astype(float)
    elif s.variant == "development":
        t["label"] = (t.seen_alp <= 0.70).astype(float)
    else:
        z = pd.read_csv(s.folder / "responses.csv", dtype={"number": str}).set_index(
            "number"
        )
        fields = ["alp", "alp_low", "alp_high", "mts0", "mts14"]
        responses = z.loc[t.number, fields].to_numpy()
        t[["seen_alp", "alp_low", "alp_high", "mts0", "mts14"]] = responses
        t["target"] = -t.seen_alp
        t["label"] = warning(t, 0.70)
        t["mts_warning"] = t[["mts0", "mts14"]].min(1) < 0.70
        assert t[["mts0", "mts14"]].notna().all().all()
    return t.reset_index(drop=True)


def warning(t, threshold):
    return np.where(t.seen_alp.isna(), np.nan, (t.seen_alp <= threshold).astype(float))


def adjudicate(disease, frame, threshold=0.70):
    """Never refill a missing or ambiguous slot. Rows without bars remain unknown."""
    x = frame.copy()
    x["suppressed"] = False
    x["slot"] = x.label
    if disease == "copd":
        assert x.um.isin([0.5, 5]).all()
        x["chosen_z"] = np.where(x.um == 0.5, x.seen_z05, x.seen_z5)
        x["slot"] = (x.chosen_z > 1.96).astype(float)
        x["suppressed"] = x.chosen_z < -1.96
    if disease == "osteo" and "alp_low" in x:
        x["label"] = warning(x, threshold)
        x["slot"] = np.where(
            x.alp_high <= threshold, 1.0, np.where(x.alp_low > threshold, 0.0, np.nan)
        )
    return x


def average_precision(y, weights, ends=None):
    """y in descending score order. Duplicated parent rows share a rank."""
    numerator = weights * y
    if ends is not None:
        starts = np.r_[0, np.flatnonzero(ends[:-1]) + 1]
        numerator = np.add.reduceat(numerator, starts, axis=-1)
        weights = np.add.reduceat(weights, starts, axis=-1)
    cumulative = weights.cumsum(axis=-1)
    precision = numerator.cumsum(axis=-1) / np.maximum(cumulative, 1)
    positives = numerator.sum(axis=-1)
    return (numerator * precision).sum(axis=-1) / np.where(positives, positives, np.nan)


def rank_metrics(g):
    rows = g.sort_values("rank")
    seen = rows[rows.label.notna()]
    y = seen.label.to_numpy()
    endings = np.r_[np.diff(seen.score) != 0, True]
    selected = rows[rows.selected]
    assert len(selected) == 5 and selected.key.nunique() == 5
    correct = selected[selected.slot == 1]
    return {
        "pool": len(g),
        "readable": len(seen),
        "positives": int(y.sum()),
        "families": g.family.nunique(),
        "ap": average_precision(y, np.ones(len(y))),
        "ap_ties": average_precision(y, np.ones(len(y)), endings),
        "hits": len(correct),
        "hit_families": correct.family.nunique(),
        "unknown": selected.slot.isna().sum(),
        "suppressed": selected.suppressed.sum(),
        "mts_warning": selected.mts_warning.sum()
        if "mts_warning" in selected
        else np.nan,
        "mae_score": (seen.score - seen.target).abs().mean()
        if g.rule.iloc[0] in METHODS
        else np.nan,
        "mean_n": g.n_fit.mean(),
        "median_nearest": g.similarity.median() if "similarity" in g else np.nan,
    }


def conditional_intervals(table):
    """Paired 95% percentile intervals, conditional on fixed out-of-family predictions."""
    base = table[table.rule == "combined"].set_index("key").sort_index()
    ids, names = pd.factorize(base.family, sort=True)
    n = len(names)
    rng = np.random.default_rng(SEED)
    weights = rng.multinomial(n, np.full(n, 1 / n), size=10000)[:, ids]
    by_rule = {}
    for name, group in table.groupby("rule", sort=False):
        assert len(group) == len(base) and group.key.nunique() == len(base)
        group = group[group.label.notna()].sort_values("rank")
        idx = base.index.get_indexer(group.key)
        assert (idx >= 0).all()
        np.testing.assert_equal(group.label.to_numpy(), base.label.to_numpy()[idx])
        by_rule[name] = average_precision(group.label.to_numpy(), weights[:, idx])
    main = by_rule["combined"]
    out = []
    for name, values in by_rule.items():
        ok = np.isfinite(main)
        assert np.array_equal(ok, np.isfinite(values))
        if ok.any():
            lo, mid, hi = np.percentile(main[ok] - values[ok], [2.5, 50, 97.5])
            rate = (main[ok] > values[ok]).mean()
        else:
            lo = mid = hi = rate = np.nan
        out.append(
            {
                "rule": name,
                "no_positive": 1 - ok.mean(),
                "gain_low": lo,
                "gain_median": mid,
                "gain_high": hi,
                "fraction_better": rate,
            }
        )
    return pd.DataFrame(out)


def overlap(table):
    result = []
    k = table[table.selected].groupby("rule")
    for (a, u), (b, v) in combinations(k, 2):
        result.append(
            {
                "first": a,
                "second": b,
                "parents": len(set(u.key) & set(v.key)),
                "same_intervention": len(set(u.id) & set(v.id)),
            }
        )
    return pd.DataFrame(result)


def compare(t):
    rows = []
    for rule, g in t.groupby("rule", sort=False):
        rows.append({"rule": rule, **rank_metrics(g)})
    stats = pd.DataFrame(rows)
    stats["ap_gain"] = stats.loc[stats.rule == "combined", "ap"].iloc[0] - stats.ap
    return stats.merge(conditional_intervals(t), on="rule", validate="1:1")


def decisions(folder, main, write):
    x = main[["id", "slot"]].drop_duplicates()
    assert x.id.is_unique
    x["outcome"] = np.where(
        x.slot == 1, "pass", np.where(x.slot == 0, "fail", "unknown")
    )
    path = folder.parents[1] / "rounds" / ROUND / "outcomes.csv"
    write_or_check(path, x[["id", "outcome"]].sort_values("id"), write)


def error_by_output(disease, t):
    rows = []
    for rule, g in t[t.rule.isin(METHODS)].groupby("rule"):
        for field in OUTCOMES[disease]:
            error = (g[field] - g["seen_" + field]).dropna()
            rows.append(
                {
                    "rule": rule,
                    "response": field,
                    "n": len(error),
                    "mae": error.abs().mean(),
                    "bias": error.mean(),
                    "rmse": np.sqrt((error**2).mean()),
                }
            )
    return pd.DataFrame(rows)


def learning(disease, folder, main, observations):
    t = pd.read_csv(folder / "subsamples.csv.gz").merge(
        observations.drop(columns="number"), on="key", validate="m:1"
    )
    t = adjudicate(disease, t)
    rows = []
    for (fraction, trial, rule), g in t.groupby(["fraction", "trial", "rule"]):
        rows.append(
            {"fraction": fraction, "trial": trial, "rule": rule, **rank_metrics(g)}
        )
    for rule, g in main[main.rule.isin(METHODS)].groupby("rule"):
        rows.append({"fraction": 1.0, "trial": 0, "rule": rule, **rank_metrics(g)})
    return pd.DataFrame(rows)


def evaluate(disease, folder, write):
    t = pd.read_csv(folder / "forecasts.csv", dtype={"number": str})
    obs = observed(Study.load(disease, folder))
    variants = {}
    for variant, part in t.groupby("variant", sort=False):
        seen = obs
        if variant == "development":
            seen = observed(Study.load(disease, folder, variant))
        scored = part.merge(
            seen, on=["key", "number"], how="left", validate="m:1", indicator=True
        )
        assert scored._merge.eq("both").all()
        variants[variant] = adjudicate(disease, scored.drop(columns="_merge"))
    main = variants["main"]
    decisions(folder, main, write)
    trail = pd.concat(variants.values(), ignore_index=True)
    if disease == "osteo":
        for threshold in [0.6, 0.8]:
            variants[f"cutoff_{threshold:g}"] = adjudicate(disease, main, threshold)
        # A descriptive post-assay subset, unavailable when choosing treatments.
        kept = main[~main.mts_warning].sort_values(["rule", "rank"]).copy()
        kept["rank"] = kept.groupby("rule").cumcount() + 1
        kept["selected"] = kept["rank"] <= 5
        variants["both_mts_preserved"] = kept
    stats = pd.concat(
        [compare(g).assign(variant=k) for k, g in variants.items()], ignore_index=True
    )
    outputs = pd.concat(
        [error_by_output(disease, g).assign(variant=k) for k, g in variants.items()],
        ignore_index=True,
    )
    pairs = pd.concat(
        [overlap(g).assign(variant=k) for k, g in variants.items()], ignore_index=True
    )
    write_or_check(folder / "performance.csv", stats, write)
    write_or_check(folder / "overlap.csv", pairs, write)
    write_or_check(folder / "errors.csv", outputs, write)
    write_or_check(folder / "observed.csv", obs, write)
    write_or_check(
        folder / "slots.csv",
        trail[trail.selected].sort_values(["variant", "rule", "rank"]),
        write,
    )
    write_or_check(folder / "curves.csv", learning(disease, folder, main, obs), write)
    print(disease)
    print(
        stats[stats.variant == "main"][
            [
                "rule",
                "positives",
                "hits",
                "unknown",
                "suppressed",
                "ap",
                "ap_gain",
                "gain_low",
                "gain_high",
                "mae_score",
            ]
        ]
        .round(3)
        .to_string(index=False)
    )


if __name__ == "__main__":
    evaluate(*options())

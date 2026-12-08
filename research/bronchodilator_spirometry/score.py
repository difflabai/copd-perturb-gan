"""Compare the frozen priorities with measured post-albuterol physiology in 2011–2012."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from forecast import PRIMARY, allocate
from spirometry import HERE, cohort, table


def summary(g):
    n = len(g)
    crossed = g.crossed.to_numpy(bool)
    fev = g.fev1_response.to_numpy(bool)
    fvc = g.fvc_response.to_numpy(bool)
    return {
        "people": n,
        "ratio_reached_070": crossed.sum(),
        "persistent": (~crossed).sum(),
        "fev1_gain_criterion": fev.sum(),
        "fvc_gain_criterion": fvc.sum(),
        "fev1_only": (fev & ~fvc).sum(),
        "fvc_only": (fvc & ~fev).sum(),
        "both": (fev & fvc).sum(),
        "persistent_with_fev1_gain": (~crossed & fev).sum(),
        "persistent_with_fvc_only": (~crossed & fvc & ~fev).sum(),
        "persistent_with_either_gain": (~crossed & (fvc | fev)).sum(),
        "crossed_without_either_gain": (crossed & ~(fvc | fev)).sum(),
        "mean_fev1_gain_ml": g.fev1_change.mean(),
        "median_fev1_gain_ml": g.fev1_change.median(),
        "mean_fvc_gain_ml": g.fvc_change.mean(),
        "median_fvc_gain_ml": g.fvc_change.median(),
    }


def measurements(d):
    g = d[d.ab]
    rows = []
    groups = {
        "all_ab": g,
        "grades_abc": d[d.abc],
        "ab_never_asthma": g[g.MCQ010.eq(2)],
        "ab_ever_asthma": g[g.MCQ010.eq(1)],
        "ab_asthma_unknown": g[~g.MCQ010.isin([1, 2])],
        "ab_current_smoker": g[g.current.eq(1)],
        "ab_former_smoker": g[g.current.eq(0)],
        "ab_pre_below_060": g[g.ratio.lt(0.60)],
        "ab_pre_060_to_065": g[g.ratio.ge(0.60) & g.ratio.lt(0.65)],
        "ab_pre_065_to_070": g[g.ratio.ge(0.65)],
    }
    for label, group in groups.items():
        rows.append({"group": label, **summary(group)})
    return pd.DataFrame(rows)


def design_weights(d):
    centers = (
        d[["SDMVSTRA", "SDMVPSU"]]
        .drop_duplicates()
        .sort_values(["SDMVSTRA", "SDMVPSU"])
        .reset_index(drop=True)
    )
    rng = np.random.default_rng(731)
    w = np.zeros((4000, len(centers)), dtype=float)
    for ids in centers.groupby("SDMVSTRA").indices.values():
        w[:, ids] = rng.multinomial(
            len(ids), np.full(len(ids), 1 / len(ids)), size=len(w)
        )
    which = pd.MultiIndex.from_frame(centers).get_indexer(
        pd.MultiIndex.from_frame(d[["SDMVSTRA", "SDMVPSU"]])
    )
    assert np.all(which >= 0)
    return w[:, which]


def performance(d, forecasts, mask):
    g = d[mask]
    y = g.crossed.to_numpy(bool)
    w = design_weights(d)[:, np.asarray(mask)]
    base = forecasts[forecasts.method.eq(PRIMARY)].loc[g.index]
    base_loss = (base.prob_cross.to_numpy() - y) ** 2
    rows = []
    for name, f in forecasts.groupby("method"):
        h = f.loc[g.index]
        prob = h.prob_cross.to_numpy()
        gain = h[["fev1_gain_ml", "fvc_gain_ml"]].to_numpy()
        loss = (prob - y) ** 2
        valid = np.isfinite(loss).all()
        improvement = loss - base_loss
        if valid:
            low, high = np.quantile((w @ improvement) / w.sum(1), [0.025, 0.975])
        else:
            low = high = np.nan
        mae = np.mean(abs(gain - g[["fev1_change", "fvc_change"]].to_numpy()), axis=0)
        for fraction in [4, 3, 2]:
            k = len(h) // fraction
            a = allocate(h.priority_score, k)
            assert np.isclose(a.sum(), k)
            rows.append(
                {
                    "method": name,
                    "people": len(g),
                    "reversals": y.sum(),
                    "budget": k,
                    "reached": a @ y,
                    "missed": (1 - a) @ y,
                    "expected_reversals": prob.sum() if valid else np.nan,
                    "brier": loss.mean(),
                    "brier_improvement_of_primary": improvement.mean(),
                    "lower": low,
                    "upper": high,
                    "fev1_mae_ml": mae[0],
                    "fvc_mae_ml": mae[1],
                    "mean_invalid_mass": h.invalid_mass.mean(),
                }
            )
    return pd.DataFrame(rows)


def all_offers(d, f):
    seen = d.ab.to_numpy()
    y = d.crossed.fillna(False).to_numpy(bool)
    models = {
        name: allocate(g.loc[d.index].priority_score, len(d) // 3)
        for name, g in f.groupby("method")
    }
    base = models[PRIMARY]
    rows = []
    for name, a in models.items():
        assert np.isclose(a.sum(), len(d) // 3)
        delta = base - a
        known_delta = delta[seen] @ y[seen]
        rows.append(
            {
                "method": name,
                "budget": a.sum(),
                "recorded_safety_exclusions_in_slots": a[
                    d.SPXBSTAT.eq(4).to_numpy()
                ].sum(),
                "verified_in_slots": a[seen].sum(),
                "known_reversals_in_slots": a[seen] @ y[seen],
                "unknown_in_slots": a[~seen].sum(),
                "lower_possible_yield": a[seen] @ y[seen],
                "upper_possible_yield": a[seen] @ y[seen] + a[~seen].sum(),
                "lower_primary_gain_over_rule": known_delta
                + np.minimum(delta[~seen], 0).sum(),
                "upper_primary_gain_over_rule": known_delta
                + np.maximum(delta[~seen], 0).sum(),
            }
        )
    return pd.DataFrame(rows)


def evaluate(cache, write):
    d = cohort(cache, "G", follow=True)
    f = pd.read_csv(HERE / "forecasts.csv").set_index("SEQN")
    assert not f.reset_index().duplicated(["SEQN", "method"]).any()
    for _, group in f.groupby("method"):
        assert set(group.index) == set(d.index)
    table(measurements(d), "measured_outcomes.csv", write)
    table(performance(d, f, d.ab), "model_scores.csv", write)
    table(performance(d, f, d.abc), "quality_sensitivity.csv", write)
    table(all_offers(d, f), "all_candidates.csv", write)
    table(
        all_offers(d[~d.SPXBSTAT.eq(4)], f),
        "without_recorded_safety_exclusions.csv",
        write,
    )
    groups = []
    for b, g in d.groupby("ab"):
        groups.append(
            {
                "post_ab": b,
                "people": len(g),
                "mean_age": g.RIDAGEYR.mean(),
                "mean_pre_ratio": g.ratio.mean(),
                "mean_pre_fev1_ml": g.SPXNFEV1.mean(),
                "mean_pre_fvc_ml": g.SPXNFVC.mean(),
                "current_smokers": g.current.eq(1).sum(),
                "former_smokers": g.current.eq(0).sum(),
                "ever_asthma": g.MCQ010.eq(1).sum(),
                "under_060": g.ratio.lt(0.60).sum(),
                "060_to_065": (g.ratio.ge(0.60) & g.ratio.lt(0.65)).sum(),
            }
        )
    table(pd.DataFrame(groups), "availability.csv", write)
    table(
        d.groupby(["ab", "SPDBRONC", "SPXBSTAT", "SPXBCMT"], dropna=False)
        .size()
        .rename("people")
        .reset_index(),
        "test_status.csv",
        write,
    )
    pair = d[d.ab][
        [
            "ratio",
            "post_ratio",
            "fev1_change",
            "fvc_change",
            "crossed",
            "fev1_response",
            "fvc_response",
        ]
    ]
    table(pair.reset_index(), "paired_observations.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    evaluate(a.cache, a.write)

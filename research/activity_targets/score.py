"""Measure recorded walking and symptom changes and score the frozen allocation."""

import argparse

import numpy as np
import pandas as pd
from forecast import PRIMARY, SIMPLE, allocate
from source import HERE, design, save


def outcomes(write):
    d = design().copy()
    d["reached"] = d.steps_post >= d.target
    d["cat_better"] = d.cat_post <= d.cat_pre - 2
    d["dyspnea_better"] = d.mmrc_post < d.mmrc_pre
    d["dyspnea_worse"] = d.mmrc_post > d.mmrc_pre
    assert d[["cat_post", "cat_pre", "mmrc_post", "mmrc_pre"]].notna().all().all()
    rows = []
    for name, g in [
        ("exact_pairs", d),
        ("maintenance_target", d[d.gap == 0]),
        ("positive_target_gap", d[d.gap > 0]),
        ("reached_target", d[d.reached]),
        ("missed_target", d[~d.reached]),
        ("target_gap_under_600", d[d.gap < 600]),
        ("target_gap_at_least_600", d[d.gap >= 600]),
        ("gain_at_least_600", d[d.gain >= 600]),
        ("gain_under_600", d[d.gain < 600]),
    ]:
        rows.append(
            {
                "group": name,
                "n": len(g),
                "reached_target": g.reached.sum(),
                "gain_ge600": (g.gain >= 600).sum(),
                "gain_ge1100": (g.gain >= 1100).sum(),
                "lost_600": (g.gain <= -600).sum(),
                "cat_improved_ge2": g.cat_better.sum(),
                "cat_worse_ge2": (g.cat_post >= g.cat_pre + 2).sum(),
                "dyspnea_improved": g.dyspnea_better.sum(),
                "dyspnea_worse": g.dyspnea_worse.sum(),
                "gain_ge600_and_cat_improved": ((g.gain >= 600) & g.cat_better).sum(),
                "median_baseline_steps": g.steps_pre.median(),
                "median_target_gap": g.gap.median(),
                "median_gain": g.gain.median(),
                "median_CAT_change": (g.cat_post - g.cat_pre).median(),
                "median_pack_years": g.pack_years.median(),
                "median_fev1_pct": g.fev1_pct.median(),
            }
        )
    save(pd.DataFrame(rows), "clinical_outcomes.csv", write)


def scores(write):
    d = design()
    f = pd.read_csv(HERE / "forecasts.csv", float_precision="round_trip")
    res = []
    picks = {}
    boot = {}
    rng = np.random.default_rng(48410)
    n = len(d)
    k = n // 3
    indices = rng.integers(n, size=(5000, n))
    ev = d.gain.to_numpy() < 600
    for method, rows in f.groupby("method", sort=False):
        g = rows.set_index("id").loc[d.index]
        np.testing.assert_array_equal(g.fold, d.fold)
        rank = g.rank_score.to_numpy()
        w = allocate(rank, k)
        np.testing.assert_allclose(w, g.review)
        hits = w @ ev
        picks[method] = hits
        res.append(
            {
                "method": method,
                "n": n,
                "events": ev.sum(),
                "slots": k,
                "found": hits,
                "missed": ev.sum() - hits,
                "mae": abs(g.predicted_gain - d.gain).mean(),
                "brier": ((g.risk - ev) ** 2).mean(),
                "mean_risk": g.risk.mean(),
                "mean_gain_forecast": g.predicted_gain.mean(),
                "observed_mean_gain": d.gain.mean(),
            }
        )
        if method in [PRIMARY, *SIMPLE]:
            ranks = np.round(rank[indices], 12)
            cutoff = np.partition(ranks, n - k, axis=1)[:, [-k]]
            above = ranks > cutoff
            ties = ranks == cutoff
            boot[method] = (above * ev[indices]).sum(axis=1) + (
                k - above.sum(axis=1)
            ) * (ties * ev[indices]).sum(axis=1) / ties.sum(axis=1)
    contrasts = []
    for method in SIMPLE:
        low, high = np.quantile(boot[PRIMARY] - boot[method], [0.025, 0.975])
        contrasts.append(
            {
                "comparator": method,
                "extra_found": picks[PRIMARY] - picks[method],
                "lower": low,
                "upper": high,
            }
        )
    save(pd.DataFrame(res), "model_results.csv", write)
    save(pd.DataFrame(contrasts), "paired_yields.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    scores(a.write)
    outcomes(a.write)

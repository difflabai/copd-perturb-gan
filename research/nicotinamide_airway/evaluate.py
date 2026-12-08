"""Compare frozen enrollment rules and RNA predictions with randomized nasal samples."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from data import HERE, design, measurements, pairs, save


def welch(nr, pl):
    a, b = np.asarray(nr), np.asarray(pl)
    var1, var0 = a.var(ddof=1) / len(a), b.var(ddof=1) / len(b)
    se = np.sqrt(var1 + var0)
    df = (var1 + var0) ** 2 / (var1**2 / (len(a) - 1) + var0**2 / (len(b) - 1))
    estimate = a.mean() - b.mean()
    width = stats.t.ppf(0.975, df) * se
    return estimate, estimate - width, estimate + width


def hc3(y, columns, coefficient):
    x = np.column_stack([np.ones(len(y)), *columns])
    assert len(y) > x.shape[1] and np.linalg.matrix_rank(x) == x.shape[1]
    inv = np.linalg.inv(x.T @ x)
    beta = inv @ x.T @ y
    leverage = np.sum((x @ inv) * x, axis=1)
    scaled = (y - x @ beta) / (1 - leverage)
    cov = (inv @ x.T * scaled**2) @ (x @ inv)
    width = stats.t.ppf(0.975, len(y) - x.shape[1]) * np.sqrt(
        cov[coefficient, coefficient]
    )
    return beta[coefficient], beta[coefficient] - width, beta[coefficient] + width


def estimate(g, baseline, post):
    active = g.arm.eq("NR").to_numpy()
    delta = g[post] - g[baseline]
    return {
        "change": welch(delta[active], delta[~active]),
        "baseline_adjusted": hc3(
            g[post].to_numpy(), [active, g[baseline].to_numpy()], 1
        ),
    }


def rna_contrasts(frames, write):
    effects = []
    for (cohort, visit), g in frames.items():
        active = g.arm.eq("NR")
        for metric, base, post in [
            ("CXCL8", "CXCL8", "outcome"),
            ("reference_normalized", "normalized", "outcome_ref"),
        ]:
            for model, (d, lo, hi) in estimate(g, base, post).items():
                effects.append(
                    {
                        "cohort": cohort,
                        "visit": visit,
                        "metric": metric,
                        "model": model,
                        "nr_n": active.sum(),
                        "placebo_n": (~active).sum(),
                        "nr_change": (g[post] - g[base])[active].mean(),
                        "placebo_change": (g[post] - g[base])[~active].mean(),
                        "difference": d,
                        "lower95": lo,
                        "upper95": hi,
                        "ratio": 2**d,
                        "ratio_low": 2**lo,
                        "ratio_high": 2**hi,
                    }
                )
    save(pd.DataFrame(effects), "treatment", write)


def forecast_errors(g, write):
    records = []
    active = g.arm.eq("NR")
    for col in [c for c in g if c.endswith("_NR")]:
        name = col[:-3]
        placebo = g[name + "_Placebo"]
        predictions = np.where(active, g[col], placebo)
        err = predictions - g.outcome
        observed = (g.outcome - g.CXCL8)[active].mean() - (g.outcome - g.CXCL8)[
            ~active
        ].mean()
        delta = (g[col] - placebo).mean()
        records.append(
            {
                "method": name,
                "assessed": len(g),
                "mae": abs(err).mean(),
                "nr_mae": abs(err[active]).mean(),
                "placebo_mae": abs(err[~active]).mean(),
                "bias": err.mean(),
                "predicted_difference": delta,
                "observed_change_difference": observed,
                "difference_error": abs(delta - observed),
            }
        )
    save(pd.DataFrame(records), "errors", write)


def enrollment(g, forecasts, write):
    results = []
    interactions = []
    active = g.arm.eq("NR").astype(int)
    for col in [c for c in forecasts if c.startswith("invite_")]:
        selector = g[col].astype(int)
        by = []
        for code in [1, 0]:
            part = g[selector.eq(code)]
            a = part.arm.eq("NR")
            change = part.outcome - part.CXCL8
            d, lo, hi = welch(change[a], change[~a])
            results.append(
                {
                    "method": col[7:],
                    "selected": code,
                    "invited_or_remaining": forecasts[col].eq(code).sum(),
                    "nr_n": a.sum(),
                    "placebo_n": (~a).sum(),
                    "nr_change": change[a].mean(),
                    "placebo_change": change[~a].mean(),
                    "difference": d,
                    "lower95": lo,
                    "upper95": hi,
                }
            )
            by.append(d)
        value, lo, hi = hc3(
            g.outcome.to_numpy(), [active, selector, g.CXCL8, active * selector], 4
        )
        interactions.append(
            {
                "method": col[7:],
                "raw_selected_minus_rest": by[0] - by[1],
                "adjusted_interaction": value,
                "lower95": lo,
                "upper95": hi,
                "shared_with_high_baseline": int(
                    (forecasts[col] * forecasts.invite_high_baseline).sum()
                ),
            }
        )
    save(pd.DataFrame(results), "enrollment", write)
    save(pd.DataFrame(interactions), "interactions", write)


def followup(cache, frames, write):
    d = design(cache).query("cohort=='COPD'")
    coverage = []
    repeat = []
    for arm in ["NR", "Placebo"]:
        group = d[d.arm.eq(arm)]
        pre = set(group.loc[group.visit.eq("baseline"), "id"])
        for visit in ["post", "followup"]:
            f = frames["COPD", visit].query("arm==@arm")
            k = int((f.outcome - f.CXCL8).le(-1).sum())
            coverage.append(
                {
                    "arm": arm,
                    "visit": visit,
                    "randomized": 20,
                    "baseline": len(pre),
                    "visit_samples": group.visit.eq(visit).sum(),
                    "paired": len(f),
                    "halved": k,
                    "unknown_randomized": 20 - len(f),
                    "halving_rate_low": k / 20,
                    "halving_rate_high": (k + 20 - len(f)) / 20,
                }
            )
        f = frames["COPD", "post"].query("arm==@arm")
        late = frames["COPD", "followup"].query("arm==@arm")
        all3 = f[["id", "CXCL8", "outcome"]].merge(
            late[["id", "outcome"]], on="id", how="left", suffixes=("_6", "_18")
        )
        for early, sub in all3.groupby((all3.outcome_6 - all3.CXCL8).le(-1)):
            repeat.append(
                {
                    "arm": arm,
                    "halved_week6": bool(early),
                    "week6_people": len(sub),
                    "assessed_week18": sub.outcome_18.notna().sum(),
                    "halved_week18": (sub.outcome_18 - sub.CXCL8).le(-1).sum(),
                    "missing_week18": sub.outcome_18.isna().sum(),
                }
            )
    save(pd.DataFrame(coverage), "coverage", write)
    save(pd.DataFrame(repeat), "persistence", write)


def stability(frames, write):
    rows = []
    summaries = []
    for visit in ["post", "followup"]:
        g = frames["COPD", visit].copy()
        g["delta"] = g.outcome - g.CXCL8
        g["drop_by_half"] = g.delta.le(-1)
        rows.append(
            g[["id", "arm", "CXCL8", "outcome", "delta", "drop_by_half"]].assign(
                visit=visit
            )
        )
        contrasts = []
        for idx in g.index:
            grp = g.drop(index=idx).groupby("arm").delta.mean()
            contrasts.append(grp.NR - grp.Placebo)
        summaries.append(
            {
                "visit": visit,
                "omissions": len(contrasts),
                "min_ratio": 2 ** min(contrasts),
                "max_ratio": 2 ** max(contrasts),
            }
        )
    save(pd.concat(rows), "measured_changes", write)
    save(pd.DataFrame(summaries), "leave_one_out", write)


def evaluate(cache, write):
    frames = {}
    for cohort in ("COPD", "Control"):
        allvis = measurements(cache, cohort, ("baseline", "post", "followup"))
        for v in ("post", "followup"):
            frames[cohort, v] = pairs(allvis, v)
    f = pd.read_csv(
        HERE / "forecasts.csv", dtype={"id": str}, float_precision="round_trip"
    )
    g = frames["COPD", "post"].merge(f, on="id", validate="one_to_one")
    assert len(g) == len(frames["COPD", "post"]) and np.allclose(
        g.CXCL8, g.baseline, atol=1e-10
    )
    rna_contrasts(frames, write)
    forecast_errors(g, write)
    enrollment(g, f, write)
    followup(cache, frames, write)
    stability(frames, write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    evaluate(a.cache, a.write)

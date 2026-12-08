"""Score frozen treatment rules, randomized comparisons and missing assessments."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t
from source import ARMS, HERE, patients, save

PRIMARY = "primary_3000"


def bootstrap_indices(arms, replicates=30000):
    rng = np.random.default_rng(20261208)
    return np.column_stack(
        [
            rng.choice(ix, (replicates, len(ix)), replace=True)
            for arm in ARMS
            if len(ix := np.flatnonzero(arms == arm))
        ]
    )


def ci(draws):
    return np.quantile(draws, [0.025, 0.975])


def policies(held, freeze, write):
    f = freeze.set_index(["method", "id"]).sort_index()
    ids = held.id
    arm = held.arm.to_numpy()
    y = held.success.to_numpy(float)
    na = arm == "NAC"
    nuisance = f.loc["logistic"].loc[ids]
    mu_n, mu_a = nuisance.NAC.to_numpy(), nuisance.AMB.to_numpy()
    mu_obs = np.where(na, mu_n, mu_a)
    probs = np.where(na, na.mean(), 1 - na.mean())
    boots = bootstrap_indices(arm)
    estimates, rows = {}, []
    methods = list(f.index.get_level_values("method").unique()) + ["all_NAC", "all_AMB"]
    for method in methods:
        if method.startswith("all_"):
            choose = np.full(len(held), method == "all_NAC")
            brier = np.nan
        else:
            model = f.loc[method].loc[ids]
            choose = model.choice.eq("NAC").to_numpy()
            assigned_p = np.where(na, model.NAC, model.AMB)
            brier = np.mean((assigned_p - y) ** 2)
        match = choose == na
        # Within-arm bootstrap keeps the realized assignment denominators fixed.
        influence = np.where(choose, mu_n, mu_a) + match * (y - mu_obs) / probs
        unadjusted = match * y / probs
        estimates[method] = influence
        low, high = ci(influence[boots].mean(1))
        rows.append(
            {
                "method": method,
                "held": len(arm),
                "choose_NAC": int(choose.sum()),
                "matches": int(match.sum()),
                "observed_successes_on_matches": int(y[match].sum()),
                "brier": brier,
                "value": influence.mean(),
                "lo": low,
                "hi": high,
                "unadjusted_value": unadjusted.mean(),
            }
        )
    save(pd.DataFrame(rows), "policy.csv", write)
    paired = []
    for method in methods:
        delta = estimates[PRIMARY] - estimates[method]
        lo, hi = ci(delta[boots].mean(1))
        if method.startswith("all_"):
            alt = np.full(len(held), method == "all_NAC")
        else:
            alt = f.loc[method].loc[ids].choice.eq("NAC").to_numpy()
        primary = f.loc[PRIMARY].loc[ids].choice.eq("NAC").to_numpy()
        paired.append(
            {
                "reference": method,
                "differing_choices": int((primary != alt).sum()),
                "primary_minus_reference": delta.mean(),
                "lo": lo,
                "hi": hi,
            }
        )
    save(pd.DataFrame(paired), "paired.csv", write)


def wilson(success, total):
    z = 1.959963984540054
    p = success / total
    center = (p + z * z / (2 * total)) / (1 + z * z / total)
    margin = (
        z * np.sqrt(p * (1 - p) / total + z * z / (4 * total**2)) / (1 + z * z / total)
    )
    return center - margin, center + margin


def risk_diff(y_n, y_a):
    pn, pa = y_n.mean(), y_a.mean()
    ln, hn = wilson(y_n.sum(), len(y_n))
    la, ha = wilson(y_a.sum(), len(y_a))
    diff = pn - pa
    return diff, diff - np.hypot(pn - ln, ha - pa), diff + np.hypot(hn - pn, pa - la)


def welch(y_n, y_a):
    n, a = len(y_n), len(y_a)
    vn, va = y_n.var(ddof=1) / n, y_a.var(ddof=1) / a
    diff = y_n.mean() - y_a.mean()
    if vn + va == 0:
        return diff, np.nan, np.nan
    df = (vn + va) ** 2 / (vn * vn / (n - 1) + va * va / (a - 1))
    margin = t.ppf(0.975, df) * np.sqrt(vn + va)
    return diff, diff - margin, diff + margin


def clinical(data, write):
    arms, effects, bounds = [], [], []
    data = data.assign(
        cough_success=data.complete & data.cough_gain.ge(1),
        cat_success=data.complete & data.cat_gain.ge(2),
    )
    for label, sample in [
        ("randomized", data),
        ("development", data.loc[data.id.le("P26")]),
        ("held", data.loc[data.id.gt("P26")]),
        (
            "ever_smoked",
            data.loc[data.smoking.isin(["Former smoker", "Current smoker"])],
        ),
        ("never_smoked", data.loc[data.smoking.eq("Never smoke")]),
    ]:
        for arm, g in sample.groupby("arm"):
            arms.append(
                {
                    "cohort": label,
                    "arm": arm,
                    "randomized": len(g),
                    "complete": g.complete.sum(),
                    "joint_success": g.success.sum(),
                    "cough_success": g.cough_success.sum(),
                    "cat_success": g.cat_success.sum(),
                    "rehospitalized": g.status.eq("Rehospitalized").sum(),
                    "lost": g.status.eq("Loss to follow-up").sum(),
                    "day0": g.day0.mean(),
                    "night0": g.night0.mean(),
                    "cat0": g.cat0.mean(),
                }
            )
        for name in [
            "success",
            "cough_success",
            "cat_success",
            "day_gain",
            "night_gain",
            "cough_gain",
            "cat_gain",
        ]:
            binary = name.endswith("success")
            g = sample if binary else sample.loc[sample.complete]
            n, a = (
                g.loc[g.arm.eq(k), name].dropna().to_numpy(float)
                for k in ["NAC", "AMB"]
            )
            diff, lo, hi = (risk_diff if binary else welch)(n, a)
            effects.append(
                {
                    "cohort": label,
                    "endpoint": name,
                    "NAC_n": len(n),
                    "AMB_n": len(a),
                    "NAC_mean": n.mean(),
                    "AMB_mean": a.mean(),
                    "NAC_minus_AMB": diff,
                    "lo": lo,
                    "hi": hi,
                }
            )
        u, v = (sample.loc[sample.arm.eq(k)] for k in ["NAC", "AMB"])
        bounds.append(
            {
                "cohort": label,
                "joint_NAC_minus_AMB_low": u.success.mean()
                - (v.success | ~v.complete).mean(),
                "joint_NAC_minus_AMB_high": (u.success | ~u.complete).mean()
                - v.success.mean(),
            }
        )
    save(pd.DataFrame(arms), "clinical.csv", write)
    save(pd.DataFrame(effects), "effects.csv", write)
    save(pd.DataFrame(bounds), "bounds.csv", write)


def adjusted_difference(y, design):
    """Treatment coefficient (second column) and HC3 t interval."""
    x = np.column_stack(design)
    beta = np.linalg.lstsq(x, y, rcond=None)[0]
    inv = np.linalg.inv(x.T @ x)
    leverage = np.sum((x @ inv) * x, axis=1)
    score = x * ((y - x @ beta) / (1 - leverage))[:, None]
    se = np.sqrt((inv @ (score.T @ score) @ inv)[1, 1])
    margin = t.ppf(0.975, len(y) - x.shape[1]) * se
    return beta[1], beta[1] - margin, beta[1] + margin


def severity(d, write):
    rows = []
    for group, frame in [
        ("all", d),
        ("ever_smoked", d.loc[d.smoking.ne("Never smoke")]),
    ]:
        for outcome, baseline in [
            ("day_gain", "day0"),
            ("night_gain", "night0"),
            ("cough_gain", "cough0"),
            ("cat_gain", "cat0"),
        ]:
            g = frame.loc[frame.complete].assign(
                cough0=lambda x: (x.day0 + x.night0) / 2
            )
            estimate, lo, hi = adjusted_difference(
                g[outcome].to_numpy(),
                [np.ones(len(g)), g.arm.eq("NAC"), g[baseline] - g[baseline].mean()],
            )
            rows.append(
                {
                    "cohort": group,
                    "endpoint": outcome,
                    "n": len(g),
                    "adjusted_NAC_minus_AMB": estimate,
                    "lo": lo,
                    "hi": hi,
                }
            )
    save(pd.DataFrame(rows), "baseline_adjusted.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    d = patients(a.cache, "scoring")
    f = pd.read_csv(HERE / "forecasts.csv")
    for method, g in f.groupby("method"):
        assert set(g.id) == set(d.loc[d.id.gt("P26"), "id"]) and g.id.is_unique
    policies(d.loc[d.id.gt("P26")], f, a.write)
    clinical(d, a.write)
    severity(d, a.write)
    audit = []
    for name, listed in [
        ("day_gain", "sheet_day_change"),
        ("night_gain", "sheet_night_change"),
        ("cat_gain", "sheet_cat_change"),
    ]:
        measured = d[name].notna()
        match = (d[name] + d[listed]).abs().lt(1e-8)
        audit.append(
            {
                "endpoint": name,
                "numeric_pairs": measured.sum(),
                "with_sheet_change": d[listed].notna().sum(),
                "opposite_sign_matches": (match & measured).sum(),
                "numeric_outcomes_in_withdrawals": (
                    measured & d.status.ne("Completed")
                ).sum(),
            }
        )
    save(pd.DataFrame(audit), "source_audit.csv", a.write)

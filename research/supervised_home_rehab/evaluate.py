"""Score frozen offers against randomized outcomes and audit the released measurements."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from scipy.stats import t
from trial import HERE, POST, baseline, measured, table

PRIMARY = "primary_3000"


def resampling(arm):
    rng = np.random.default_rng(3442)
    groups = [np.flatnonzero(arm == code) for code in (1, 2)]
    return np.column_stack([rng.choice(ids, size=(20000, len(ids))) for ids in groups])


def score(held, forecasts, write):
    arm = held.GROUP.to_numpy(int)
    y = (held.PRE_ADL - held.POST_ADL).to_numpy()
    fits = {
        name: frame.set_index("participant").loc[held.index]
        for name, frame in forecasts.groupby("method")
    }
    ridge = fits["ridge"][["gain_arm1", "gain_arm2"]].to_numpy()
    k = arm - 1
    n = len(y)
    ix = np.arange(n)
    residual = y - ridge[ix, k]
    sample = resampling(arm)
    offers = {name: frame.offer_arm2.to_numpy() for name, frame in fits.items()}
    offers.update(all_arm1=np.zeros(n), all_arm2=np.ones(n))
    summaries, aug, raw = [], {}, {}
    for name, q in offers.items():
        policy = np.column_stack([1 - q, q])
        match = policy[ix, k]
        raw[name] = 2 * match * y
        aug[name] = (policy * ridge).sum(axis=1) + 2 * match * residual
        pred_error = np.nan
        if name in fits:
            pred = fits[name][["gain_arm1", "gain_arm2"]].to_numpy()[ix, k]
            pred_error = abs(y - pred).mean()
        summaries.append(
            (
                name,
                q.sum(),
                match.sum(),
                abs(q - offers[PRIMARY]).sum(),
                aug[name].mean(),
                raw[name].mean(),
                pred_error,
            )
        )
    table(
        "policy_values.csv",
        pd.DataFrame(
            summaries,
            columns=[
                "policy",
                "offers_arm2",
                "matched_assignments",
                "choices_different_from_primary",
                "adjusted_gain",
                "unadjusted_gain",
                "assigned_arm_mae",
            ],
        ),
        write,
    )
    contrasts = []
    for comparator in ["all_arm1", "all_arm2", "ridge", "training_mean"]:
        delta = aug[PRIMARY] - aug[comparator]
        lo, hi = np.quantile(delta[sample].mean(axis=1), [0.025 / 3, 1 - 0.025 / 3])
        contrasts.append(
            (comparator, delta.mean(), lo, hi, (raw[PRIMARY] - raw[comparator]).mean())
        )
    table(
        "contrasts.csv",
        pd.DataFrame(
            contrasts,
            columns=[
                "comparator",
                "primary_minus_comparator",
                "simultaneous_low",
                "simultaneous_high",
                "unadjusted_difference",
            ],
        ),
        write,
    )


def summarize(d, write):
    rows, randomized = [], []
    for part, frame in [("development", d[~d.held]), ("held", d[d.held]), ("all", d)]:
        for domain in ["ADL", "BAL", "COG", "FEV1", "FVC", "FEV1_FVC"]:
            sign = -1 if domain == "ADL" else 1
            groups = []
            for arm, a in frame.groupby("GROUP"):
                pre, post = a[f"PRE_{domain}"], a[f"POST_{domain}"]
                gain = sign * (post - pre)
                assert gain.notna().all()
                groups.append(gain.to_numpy())
                rows.append(
                    (
                        part,
                        domain,
                        int(arm),
                        len(a),
                        pre.mean(),
                        post.mean(),
                        gain.mean(),
                        gain.std(),
                        gain.min(),
                        gain.max(),
                        (gain > 0).sum(),
                        (gain == 0).sum(),
                        (gain < 0).sum(),
                        gain.round(6).nunique(),
                    )
                )
            one, two = groups
            var = np.array([g.var(ddof=1) / len(g) for g in groups])
            se = np.sqrt(var.sum())
            df = var.sum() ** 2 / sum(
                v**2 / (len(g) - 1) for v, g in zip(var, groups, strict=True)
            )
            diff = one.mean() - two.mean()
            margin = se * t.ppf(0.975, df)
            randomized.append((part, domain, diff, diff - margin, diff + margin))
    table(
        "outcomes.csv",
        pd.DataFrame(
            rows,
            columns=[
                "split",
                "domain",
                "arm",
                "n",
                "before_mean",
                "after_mean",
                "mean_gain",
                "sd_gain",
                "worst_gain",
                "best_gain",
                "improved",
                "unchanged",
                "worsened",
                "distinct_changes",
            ],
        ),
        write,
    )
    table(
        "randomized.csv",
        pd.DataFrame(
            randomized,
            columns=[
                "split",
                "domain",
                "arm1_minus_arm2_gain",
                "welch_low",
                "welch_high",
            ],
        ),
        write,
    )


def audit(d, write):
    rows = []
    for arm, a in d.groupby("GROUP"):
        rules = {
            "age_outside_45_85": ~a.AGE.between(45, 85),
            "MoCA_at_most_24": a.PRE_COG <= 24,
            "FEV1_at_most_50": a.PRE_FEV1 <= 50,
            "FEV1_FVC_at_least_70": a.PRE_FEV1_FVC >= 70,
            "FEV1_FVC_above_100": a.PRE_FEV1_FVC > 100,
            "passes_all_literal_numeric_cutoffs": a.AGE.between(45, 85)
            & (a.PRE_COG > 24)
            & (a.PRE_FEV1 > 50)
            & (a.PRE_FEV1_FVC < 70),
        }
        for time in ["PRE_ADL", "POST_ADL"]:
            rules[f"{time}_hundredths_above_59"] = (
                a[time].mul(100).round().astype(int) % 100
            ) > 59
        for visit in ["PRE", "POST"]:
            quotient = 100 * a[f"{visit}_FEV1"] / a[f"{visit}_FVC"]
            rules[f"{visit}_ratio_within_one_of_quotient"] = (
                a[f"{visit}_FEV1_FVC"] - quotient
            ).abs() <= 1
        for rule, matches in rules.items():
            rows.append((int(arm), rule, len(a), int(matches.sum())))
    table(
        "source_checks.csv",
        pd.DataFrame(rows, columns=["arm", "check", "total", "count"]),
        write,
    )


def possible_benefit(d, write):
    # Each pairing preserves both empirical gain distributions. Outcomes for the
    # other assigned program were never observed in any actual individual.
    rows = []
    for part, a in [("held", d[d.held]), ("all", d)]:
        gain = a.PRE_ADL - a.POST_ADL
        one = gain[a.GROUP == 1].to_numpy()
        two = gain[a.GROUP == 2].to_numpy()
        favors_two = (two[:, None] > one[None, :]).astype(int)
        ends = []
        for maximize in (False, True):
            i, j = linear_sum_assignment(favors_two, maximize=maximize)
            ends.append(favors_two[i, j].sum())
        rows.append((part, len(one), *ends))
    table(
        "possible_benefit.csv",
        pd.DataFrame(
            rows,
            columns=[
                "split",
                "people_per_arm",
                "min_pairs_favoring_arm2",
                "max_pairs_favoring_arm2",
            ],
        ),
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    d = measured(args.cache, baseline(args.cache), POST)
    held = d[d.held]
    f = pd.read_csv(HERE / "forecasts.csv")
    assert len(held) == 30 and set(f.participant) == set(held.index)
    score(held, f, args.write)
    summarize(d, args.write)
    audit(d, args.write)
    possible_benefit(d, args.write)

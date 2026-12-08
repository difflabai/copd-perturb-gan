"""Compare frozen risks and offers with recorded randomized assignments and outcomes."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from source import HERE, patients, save

PRIMARY = "primary_3000"
BASELINES = ["arm_rate", "logistic", "stratum", "prior_admissions", "prior_days"]


def resample(groups, rng):
    groups = np.asarray(groups)
    return np.concatenate(
        [
            rng.choice(ids, (4000, len(ids)), replace=True)
            for g in np.unique(groups)
            if len(ids := np.flatnonzero(groups == g))
        ],
        axis=1,
    )


def interval(values):
    return np.quantile(values, [0.025, 0.975])


def policies(d, write):
    f = pd.read_csv(HERE / "forecasts.csv")
    d = d.loc[d.held].set_index("id").sort_index()
    models = {m: g.set_index("id").sort_index() for m, g in f.groupby("method")}
    for frame in models.values():
        pd.testing.assert_index_equal(frame.index, d.index)
        np.testing.assert_allclose(frame.offer.sum(), 30)
    a = d.arm.eq("HF").to_numpy()
    y = d.admitted.to_numpy()
    known = np.isfinite(y)
    b = resample(a, np.random.default_rng(52309))
    m0, m1 = models["logistic"][["LTOT", "HF"]].to_numpy().T
    zeros = np.nan_to_num(y)
    q0 = m0 + 2 * (~a) * (zeros - m0)
    q1 = m1 + 2 * a * (zeros - m1)
    values, calibration, paired = [], [], []
    for name, frame in models.items():
        offer = frame.offer.to_numpy()
        individuals = (1 - offer) * q0 + offer * q1
        ipw = 2 * ((1 - offer) * (~a) + offer * a) * zeros
        observed = np.where(known, individuals, np.nan)
        lo, hi = interval(np.nanmean(observed[b], axis=1))
        values.append(
            [name, known.sum(), np.nanmean(observed), lo, hi, ipw[known].mean()]
        )
        if frame.HF.notna().all():
            p = np.where(a, frame.HF, frame.LTOT)
            for arm, group in [("all", known), ("HF", known & a), ("LTOT", known & ~a)]:
                calibration.append(
                    [
                        name,
                        arm,
                        group.sum(),
                        p[group].mean(),
                        y[group].mean(),
                        np.mean((y[group] - p[group]) ** 2),
                    ]
                )
    for name in BASELINES:
        diff = models[name].offer.to_numpy() - models[PRIMARY].offer.to_numpy()
        z = diff * (q1 - q0)
        coeff = 2 * diff * (2 * a.astype(float) - 1)
        lo, hi = interval(np.nanmean(np.where(known, z, np.nan)[b], axis=1))
        ipw = coeff * zeros
        paired.append(
            [
                name,
                z[known].mean(),
                lo,
                hi,
                ipw[known].mean(),
                (z.sum() + np.minimum(0, coeff[~known]).sum()) / len(d),
                (z.sum() + np.maximum(0, coeff[~known]).sum()) / len(d),
                abs(diff).sum() / 2,
            ]
        )
    save(
        pd.DataFrame(
            values,
            columns=[
                "method",
                "observed",
                "aipw_admission",
                "lower",
                "upper",
                "ipw_admission",
            ],
        ),
        "policy.csv",
        write,
    )
    save(
        pd.DataFrame(
            calibration,
            columns=["method", "arm", "observed", "predicted", "actual", "brier"],
        ),
        "calibration.csv",
        write,
    )
    save(
        pd.DataFrame(
            paired,
            columns=[
                "comparator",
                "fewer_admitted",
                "lower",
                "upper",
                "ipw_fewer",
                "missing_bound_low",
                "missing_bound_high",
                "offers_exchanged",
            ],
        ),
        "paired.csv",
        write,
    )


def clinical(d, write):
    rows, contrasts = [], []
    d = d.copy()
    d["past"] = d.prior_admissions.gt(0)
    d["admission_change"] = d.admissions - d.prior_admissions
    d["day_change"] = d.days - d.prior_days
    for endpoint in [
        "admitted",
        "admissions",
        "days",
        "exa",
        "prior_exa",
        "prior_admissions",
        "prior_days",
        "admission_change",
        "day_change",
    ]:
        delta = {}
        for stratum, g in [
            ("all", d),
            ("none", d.loc[~d.past]),
            ("previous", d.loc[d.past]),
        ]:
            results = []
            for arm in ["LTOT", "HF"]:
                v = g.loc[g.arm.eq(arm), endpoint].dropna().to_numpy()
                rng = np.random.default_rng(
                    711
                    + (arm == "HF") * 101
                    + (stratum == "none") * 303
                    + (stratum == "previous") * 404
                )
                sample = rng.choice(v, (4000, len(v))).mean(1)
                results.append((v.mean(), sample))
                rows.append([endpoint, stratum, arm, len(v), v.sum(), v.mean()])
            point, draws = results[0][0] - results[1][0], results[0][1] - results[1][1]
            delta[stratum] = point, draws
            contrasts.append([endpoint, stratum, point, *interval(draws)])
        point = delta["previous"][0] - delta["none"][0]
        draws = delta["previous"][1] - delta["none"][1]
        contrasts.append([endpoint, "previous_minus_none", point, *interval(draws)])
    save(
        pd.DataFrame(
            rows,
            columns=["endpoint", "prior_admission", "arm", "observed", "total", "mean"],
        ),
        "clinical.csv",
        write,
    )
    save(
        pd.DataFrame(
            contrasts,
            columns=["endpoint", "prior_admission", "ltot_minus_hf", "lower", "upper"],
        ),
        "contrasts.csv",
        write,
    )
    # Compare expected admission counts at the same pooled baseline hospital burden.
    v = d.dropna(subset=["admissions"]).copy()
    x = np.column_stack(
        [np.ones(len(v)), v.arm.eq("HF"), v.log_prior_admissions, v.log_prior_days]
    )
    y = v.admissions.to_numpy()
    coef = -np.linalg.lstsq(x, y, rcond=None)[0][1]
    b = resample(v.arm, np.random.default_rng(95022))
    estimates = [-np.linalg.lstsq(x[i], y[i], rcond=None)[0][1] for i in b]
    save(
        pd.DataFrame(
            [[len(v), coef, *interval(estimates)]],
            columns=["n", "adjusted_ltOT_minus_hf", "lower", "upper"],
        ),
        "baseline_adjusted.csv",
        write,
    )


def history_bounds(d, write):
    # Extremize the interaction over all assignments of the missing *histories*.
    # Work within observed outcomes, which can differ by endpoint.
    rows = []
    for endpoint in ["admitted", "admissions", "days", "exa"]:
        observed = d.dropna(subset=[endpoint])
        h = observed[observed.arm.eq("HF")]
        c = observed[observed.arm.eq("LTOT")]
        assert h.prior_exa.notna().all()
        high = c.loc[c.prior_exa.ge(2), endpoint]
        low = c.loc[c.prior_exa.lt(2), endpoint]
        missing = np.sort(c.loc[c.prior_exa.isna(), endpoint])
        active = h.groupby(h.prior_exa.ge(2))[endpoint].mean()
        v = []
        if not len(high) or not len(low):
            continue
        for k in range(len(missing) + 1):
            for ordered in (missing, missing[::-1]):
                high_diff = (high.sum() + ordered[:k].sum()) / (len(high) + k) - active[
                    True
                ]
                low_diff = (low.sum() + ordered[k:].sum()) / (
                    len(low) + len(missing) - k
                ) - active[False]
                v.append([high_diff, low_diff, high_diff - low_diff])
        measures = ["frequent", "infrequent", "frequent_minus_infrequent"]
        complete_case = np.array(
            [high.mean() - active[True], low.mean() - active[False]]
        )
        points = [*complete_case, complete_case[0] - complete_case[1]]
        for i, measure in enumerate(measures):
            rows.append(
                [
                    endpoint,
                    measure,
                    len(h),
                    len(high),
                    len(low),
                    len(missing),
                    points[i],
                    min(r[i] for r in v),
                    max(r[i] for r in v),
                ]
            )
    save(
        pd.DataFrame(
            rows,
            columns=[
                "endpoint",
                "group",
                "observed_HF",
                "known_frequent_LTOT",
                "known_infrequent_LTOT",
                "missing_history_LTOT",
                "complete_history_ltOT_minus_hf",
                "possible_low",
                "possible_high",
            ],
        ),
        "history_bounds.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    data = patients(args.cache, "scoring")
    policies(data, args.write)
    clinical(data, args.write)
    history_bounds(data, args.write)

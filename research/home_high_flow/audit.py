"""Stress-test the published control column after discovering its monotonicity."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from evaluate import BASELINES, PRIMARY, interval, resample
from source import HERE, patients, save


def audit(cache, write):
    d = patients(cache, "scoring")
    rows = []
    for arm, g in d.groupby("arm"):
        for measure, previous in [
            ("admissions", "prior_admissions"),
            ("days", "prior_days"),
        ]:
            change = g[measure] - g[previous]
            rows.append(
                [
                    arm,
                    measure,
                    len(g),
                    g[previous].sum(),
                    g[measure].sum(),
                    change.lt(0).sum(),
                    change.eq(0).sum(),
                    change.gt(0).sum(),
                    ((g[previous] > 0) & (g[measure] > 0)).sum(),
                    (g[previous] > 0).sum(),
                ]
            )
    save(
        pd.DataFrame(
            rows,
            columns=[
                "arm",
                "outcome",
                "n",
                "prior_total",
                "study_total",
                "lower_than_prior",
                "equal_to_prior",
                "higher_than_prior",
                "both_positive",
                "prior_positive",
            ],
        ),
        "column_audit.csv",
        write,
    )
    risks = pd.read_csv(HERE / "forecasts.csv")
    d = d.set_index("id").sort_index()
    b = resample(d.arm, np.random.default_rng(90194))
    held = d[d.held]
    offers = {m: g.set_index("id").loc[held.index] for m, g in risks.groupby("method")}
    a = held.arm.eq("HF").to_numpy()
    hboot = resample(a, np.random.default_rng(52309))
    m0, m1 = offers["logistic"][["LTOT", "HF"]].to_numpy().T
    rows, rules = [], []
    for label, subtract in [("printed", False), ("subtract_control_baseline", True)]:
        mask = d.arm.eq("LTOT") & subtract
        admissions = d.admissions - mask * d.prior_admissions
        days = d.days - mask * d.prior_days
        assert admissions.min() >= 0 and days.min() >= 0
        admitted = admissions.gt(0)
        for name, v in [
            ("people_admitted", admitted),
            ("admissions", admissions),
            ("bed_days", days),
        ]:
            active, control = d.arm.eq("HF").to_numpy(), d.arm.eq("LTOT").to_numpy()
            vals = v.to_numpy(float)
            contrast = vals[control].mean() - vals[active].mean()
            # The resampler concatenates HF then LTOT, preserving arm sizes.
            nh = active.sum()
            assert np.all(active[b[:, :nh]]) and np.all(control[b[:, nh:]])
            rep = vals[b[:, nh:]].mean(1) - vals[b[:, :nh]].mean(1)
            rows.append(
                [
                    label,
                    name,
                    vals[active].mean(),
                    vals[control].mean(),
                    contrast,
                    *interval(rep),
                ]
            )
        y = admitted.loc[held.index].to_numpy(float)
        q0 = m0 + 2 * (~a) * (y - m0)
        q1 = m1 + 2 * a * (y - m1)
        for method in BASELINES:
            diff = offers[method].offer - offers[PRIMARY].offer
            z = diff.to_numpy() * (q1 - q0)
            rules.append([label, method, z.mean(), *interval(z[hboot].mean(1))])
    save(
        pd.DataFrame(
            rows,
            columns=[
                "interpretation",
                "endpoint",
                "HF",
                "LTOT",
                "ltot_minus_hf",
                "lower",
                "upper",
            ],
        ),
        "encoding_sensitivity.csv",
        write,
    )
    save(
        pd.DataFrame(
            rules,
            columns=[
                "interpretation",
                "comparator",
                "fewer_admitted",
                "lower",
                "upper",
            ],
        ),
        "encoding_policy.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    audit(a.cache, a.write)

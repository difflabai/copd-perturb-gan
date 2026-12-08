"""Independently reconstruct the baseline-adjusted symptom contrasts in Table 5."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import nct, t
from source import save, source


def contrasts(path):
    measures = {"diary": ("bcss_ave_base", "bcss_changew8")}
    for domain in ("total", "activity", "impacts", "symptoms"):
        measures[domain] = (f"sgrq_{domain}_score_visit1", f"sgrq_{domain}_changew8")
    rows = []
    for name, (baseline, change) in measures.items():
        d = pd.read_csv(path, usecols=["randassign", baseline, change]).dropna()
        design = np.column_stack(
            [np.ones(len(d)), d.randassign.eq("active"), d[baseline]]
        )
        y = -d[change].to_numpy()
        beta, _, rank, _ = np.linalg.lstsq(design, y, rcond=None)
        assert rank == 3
        df = len(y) - rank
        s2 = np.square(y - design @ beta).sum() / df
        se = np.sqrt(s2 * np.linalg.inv(design.T @ design)[1, 1])
        half = t.ppf(0.975, df) * se
        rows.append(
            [
                name,
                len(d),
                beta[1],
                beta[1] - half,
                beta[1] + half,
                2 * t.sf(abs(beta[1] / se), df),
            ]
        )
    return pd.DataFrame(
        rows,
        columns=["measure", "complete", "adjusted_improvement", "lower", "upper", "p"],
    )


def planning(path):
    # Balanced, independent groups with a common variance and two-sided alpha .05.
    d = pd.read_csv(path, usecols=["randassign", "sgrq_total_changew8"])
    summary = d.groupby("randassign").sgrq_total_changew8.agg(["count", "var"])
    pooled = np.sqrt(np.average(summary["var"], weights=summary["count"] - 1))
    rows = []
    for target in (3, 4):
        for sd in (pooled, 10.0):
            for power in (0.80, 0.90):
                for n in range(2, 1000):
                    df = 2 * n - 2
                    cut = t.ppf(0.975, df)
                    nc = target / (sd * np.sqrt(2 / n))
                    achieved = nct.sf(cut, df, nc) + nct.cdf(-cut, df, nc)
                    if achieved >= power:
                        rows.append([target, sd, power, n, int(np.ceil(n / 0.85))])
                        break
    return pd.DataFrame(
        rows,
        columns=[
            "target_between_arm_points",
            "assumed_sd",
            "power",
            "complete_per_arm",
            "enrol_per_arm_15pct_loss",
        ],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    path = source(args.cache)
    save(contrasts(path), "adjusted.csv", args.write)
    save(planning(path), "planning.csv", args.write)

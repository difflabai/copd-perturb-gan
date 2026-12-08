"""Score frozen day-three risk and review yield, and audit recorded hospital endpoints."""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from cohort import HERE, cohort, endpoints, save, source
from sklearn.metrics import roc_auc_score

sys.path.insert(0, str(HERE.parent / "exertional_oxygen"))
from forecast_walks import allocate


def held_scores(held, forecasts, write):
    linked = held.merge(forecasts, on="id", validate="one_to_one")
    assert len(linked) == len(held) == len(forecasts) == 534
    rows = []
    for subset, group in [
        ("all", linked),
        (
            "exclude_day_zero",
            linked.loc[~(linked.stability.eq(1) & linked.time_to_stability.eq(0))],
        ),
    ]:
        y = group.delayed.to_numpy(int)
        capacity = len(group) // 4
        for method in forecasts.columns.drop("id"):
            p = group[method].to_numpy()
            found = allocate(p, capacity) @ y
            rows.append(
                {
                    "subset": subset,
                    "method": method,
                    "n": len(y),
                    "delayed": y.sum(),
                    "capacity": capacity,
                    "mean_risk": p.mean(),
                    "brier": np.mean((y - p) ** 2),
                    "auc": roc_auc_score(y, p),
                    "found": found,
                    "sensitivity": found / y.sum(),
                }
            )
    save(pd.DataFrame(rows), "scores.csv", write)
    y = linked.delayed.to_numpy(int)
    gan, real = linked.primary_3000.to_numpy(), linked.logistic.to_numpy()

    def differences(idx):
        k = len(idx) // 4
        outcome, p, q = y[idx], gan[idx], real[idx]
        return [
            np.mean((outcome - p) ** 2 - (outcome - q) ** 2),
            (allocate(p, k) - allocate(q, k)) @ outcome,
        ]

    estimate = differences(np.arange(len(y)))
    rng = np.random.default_rng(739)
    samples = [differences(rng.integers(len(y), size=len(y))) for _ in range(5000)]
    lo, hi = np.quantile(samples, [0.025, 0.975], axis=0)
    save(
        pd.DataFrame(
            {
                "metric": ["brier", "cases_found"],
                "gan_minus_real": estimate,
                "lo": lo,
                "hi": hi,
            }
        ),
        "comparison.csv",
        write,
    )


def clinical(frame, write):
    frame = frame.assign(
        stable3=~frame.delayed,
        live_discharge7=frame.discharge.eq(1)
        & frame.death.eq(0)
        & frame.hospitalization.le(7),
    )
    assert frame.death.isin([0, 1]).all() and frame.discharge.isin([0, 1]).all()
    assert (
        frame.hospitalization.notna().all()
        and frame.intubation.dropna().isin([0, 1]).all()
    )
    rows = []
    for site, group in [("all", frame), *frame.groupby("hospital")]:
        for arm, part in group.groupby("steroid"):
            rows.append(
                {
                    "site": site,
                    "steroid": arm,
                    "n": len(part),
                    "stable3": part.stable3.sum(),
                    "live_discharge7": part.live_discharge7.sum(),
                    "death": part.death.sum(),
                    "intubation": part.intubation.sum(),
                    "intubation_known": part.intubation.count(),
                }
            )
    save(pd.DataFrame(rows), "clinical.csv", write)
    rows = []
    for site, group in frame.groupby("hospital"):
        rows.append(
            {
                "site": site,
                "n": len(group),
                "stability_day0": (
                    group.stability.eq(1) & group.time_to_stability.eq(0)
                ).sum(),
                "left_by3_without_stability": (
                    group.delayed & group.hospitalization.le(3)
                ).sum(),
                "died_by3_without_stability": (
                    group.delayed & group.hospitalization.le(3) & group.death.eq(1)
                ).sum(),
                "recorded_death_and_discharge": (
                    group.death.eq(1) & group.discharge.eq(1)
                ).sum(),
                "neither_death_nor_discharge": (
                    group.death.eq(0) & group.discharge.eq(0)
                ).sum(),
                "censored": group.non_informative_cencoring.eq(1).sum(),
                "stable_time_after_stay": (
                    group.stability.eq(1)
                    & (group.time_to_stability > group.hospitalization)
                ).sum(),
            }
        )
    save(pd.DataFrame(rows), "coding.csv", write)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    path = source(args.cache)
    frame = endpoints(path, cohort(path), development_only=False)
    held_scores(
        frame.loc[frame.hospital.eq(1)], pd.read_csv(HERE / "forecasts.csv"), args.write
    )
    clinical(frame, args.write)

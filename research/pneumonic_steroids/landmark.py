"""Count later outcomes in patients still hospitalized after the third day."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from cohort import cohort, endpoints, save, source
from scipy.stats import binomtest


def difference(a, n, b, m):
    p, q = a / n, b / m
    l1, u1 = binomtest(a, n).proportion_ci(method="wilson")
    l0, u0 = binomtest(b, m).proportion_ci(method="wilson")
    return p - q, p - q - np.hypot(p - l1, u0 - q), p - q + np.hypot(u1 - p, q - l0)


def landmark(frame):
    keep = frame.loc[frame.hospitalization.gt(3)].copy()
    keep["live_discharge7"] = (
        keep.discharge.eq(1) & keep.death.eq(0) & keep.hospitalization.le(7)
    )
    rows = []
    for label, group in [
        ("development", keep.loc[keep.hospital.ne(1)]),
        ("Kameda", keep.loc[keep.hospital.eq(1)]),
    ]:
        for outcome in ["death", "live_discharge7"]:
            delayed = group.loc[group.delayed, outcome]
            early = group.loc[~group.delayed, outcome]
            rd, lo, hi = difference(
                int(delayed.sum()), len(delayed), int(early.sum()), len(early)
            )
            rows.append(
                {
                    "cohort": label,
                    "outcome": outcome,
                    "delayed_events": delayed.sum(),
                    "delayed_n": len(delayed),
                    "early_events": early.sum(),
                    "early_n": len(early),
                    "difference": rd,
                    "lo": lo,
                    "hi": hi,
                }
            )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    path = source(args.cache)
    save(
        landmark(endpoints(path, cohort(path), development_only=False)),
        "landmark.csv",
        args.write,
    )

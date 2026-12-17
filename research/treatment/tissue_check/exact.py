"""Exhaust label allocations in each DISARM smoking stratum without storing participant data."""

import argparse
import math
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

from disarm import (
    EXTRA,
    FOR,
    MAIN,
    OTHER,
    REFS,
    SMALL,
    SMOKE,
    SMOKING,
    TRIAL,
    directions,
    load,
)
from tissue import HERE, emit, read


def assignments(v, n):
    """Sorted differences in means over every subset of size n."""
    v = np.asarray(v, float)
    if not 0 < n < len(v) or not np.isfinite(v).all():
        raise ValueError("Bad stratum")
    count = math.comb(len(v), n)
    idx = np.fromiter(
        (i for group in combinations(range(len(v)), n) for i in group),
        dtype=np.int32,
        count=count * n,
    ).reshape(count, n)
    total = v[idx].sum(1)
    return np.sort(total / n - (v.sum() - total) / (len(v) - n))


def tails(x, y, observed):
    threshold = max(0, abs(observed) * 2 - 1e-12)
    if not threshold:
        return len(x) * len(y)
    return int(
        (
            np.searchsorted(y, -threshold - x, side="right")
            + (len(y) - np.searchsorted(y, threshold - x, side="left"))
        ).sum()
    )


def distribution(scores, active, stratum):
    vec = []
    raw = []
    for label in SMOKING:
        decision = stratum == label
        x = scores[decision]
        z = active[decision]
        vec.append(assignments(x, int(z.sum())))
        raw.append(np.mean(x[z]) - np.mean(x[~z]))
    observed = float(np.mean(raw))
    draws = len(vec[0]) * len(vec[1])
    count = tails(*vec, observed)
    return observed, count, draws


def compute(folder, check):
    trial = read(HERE / "trial.csv")
    m, data, base = load(folder, True)
    _, axis, ext, i, _ = directions(base)
    records = []
    for group in [MAIN, OTHER]:
        for label in ["stratified", "stable"]:
            mask = m.treatment.isin([FOR, group]) & ((label == "stratified") | m.stable)
            active = m.treatment.eq(group)[mask].to_numpy()
            status = m.smoking_status_pre[mask].to_numpy()
            for scale, v in data.items():
                y = v[mask.to_numpy()]
                for title in [SMOKE, *REFS, SMALL, EXTRA, *TRIAL]:
                    z = y @ axis[title] if title in axis else y[:, i] @ ext[title]
                    effect, n, total = distribution(z, active, status)
                    raw = trial[
                        trial.group.eq(group)
                        & trial.subset.eq(label)
                        & trial.scale.eq(scale)
                        & trial["view"].eq(title)
                    ]
                    if len(raw) != 1:
                        raise ValueError("Ambiguous match")
                    r = raw.iloc[0]
                    np.testing.assert_allclose(r.projection, effect, rtol=0, atol=1e-12)
                    records.append(
                        {
                            "group": group,
                            "subset": label,
                            "scale": scale,
                            "view": title,
                            "difference": effect,
                            "simulated_p": r.p,
                            "assignments": total,
                            "tail": n,
                            "exact_p": n / total,
                        }
                    )
    t = pd.DataFrame(records)
    emit("exact.csv", t, check)
    print(t[t["view"].eq(SMOKE)].round(6).to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--check", action="store_true")
    compute(**vars(p.parse_args()))

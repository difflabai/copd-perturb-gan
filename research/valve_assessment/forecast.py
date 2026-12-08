"""Compare frozen forecasts from the Korean and UK sources without loading validation outcomes."""

import argparse
import hashlib
from itertools import product

import numpy as np
import pandas as pd
from scipy.stats import norm

from baseline import targets
from source import HERE, SOURCES, UK_BASELINE, csv_file, values

STEPS = (750, 1500, 3000)
SEEDS = (22, 251)
SLOPES = (0, -0.30, -0.17, -0.49)


def average(changes, threshold=26):
    return np.array([changes.mean(), (changes >= threshold).mean()])


def conditional(pairs, queries, mass):
    # In one dimension the k closest points form a contiguous sorted window.
    # Window starts change at the midpoint of the outgoing and incoming predictor.
    sorted_pairs = pairs[np.argsort(pairs[:, 0], kind="stable")]
    x, y = sorted_pairs.T
    k = round(len(x) * mass)
    starts = np.searchsorted((x[:-k] + x[k:]) / 2, queries, side="left")
    stats = np.column_stack((y, y >= 26))
    totals = np.vstack((np.zeros(2), stats.cumsum(axis=0)))
    return (totals[starts + k] - totals[starts]) / k


def three_nearest(raw, x):
    distances = abs(raw[:, 0] - x)
    boundary = np.partition(distances, 2)[2]
    tied = np.isclose(distances, boundary, atol=1e-12, rtol=0)
    closer = (distances < boundary) & ~tied
    w = (closer + (3 - closer.sum()) * tied / tied.sum()) / 3
    return w @ np.column_stack((raw[:, 1], raw[:, 1] >= 26))


def forecast():
    rows = []
    groups = pd.read_csv(HERE / "baselines.csv")
    for src in SOURCES:
        raw = values(src)
        archives = {}
        for variant, seed in product(("primary", "challenger"), SEEDS):
            with np.load(HERE / "weights" / f"{src}-{variant}-{seed}.npz") as a:
                assert a["arm"].item() == src
                assert (
                    a["input_sha256"].item()
                    == hashlib.sha256(
                        np.asarray(raw, dtype="<f8").tobytes()
                    ).hexdigest()
                )
                np.testing.assert_allclose(a["mean"], raw.mean(axis=0))
                np.testing.assert_allclose(a["sd"], raw.std(axis=0))
                for step in STEPS:
                    archives[variant, seed, step] = (
                        a[f"draws_{step}"].astype(float) * a["sd"] + a["mean"]
                    )
        for group in groups.itertuples():
            for shape in (
                ("mean",)
                if group.group == "impact"
                else ("entropy", "mean", "endpoints")
            ):
                x, w = targets(group, shape)

                def record(method, stats, variant="", seed="", step=0, mass=0, slope=0):
                    pointwise = np.broadcast_to(stats, (len(x), 2))
                    delta, prob = w @ pointwise
                    slope_in_group = (
                        w
                        @ ((x - group.mean_m) * (pointwise[:, 0] - delta))
                        / group.sd_m**2
                        if len(x) > 1
                        else np.nan
                    )
                    rows.append(
                        dict(
                            source=src,
                            group=group.group,
                            shape=shape,
                            method=method,
                            variant=variant,
                            seed=seed,
                            step=step,
                            mass=mass,
                            slope=slope,
                            mean_change_m=delta,
                            mean_followup_m=group.mean_m + delta,
                            probability=prob,
                            within_slope=slope_in_group,
                        )
                    )

                if src == "uk":
                    y = raw[:, 0]
                    for b in SLOPES:
                        shift = b * (x - UK_BASELINE)
                        record(
                            "empirical",
                            np.array([average(y + v) for v in shift]),
                            slope=b,
                        )
                        record(
                            "normal",
                            np.column_stack(
                                (
                                    y.mean() + shift,
                                    norm.sf(
                                        26, loc=y.mean() + shift, scale=y.std(ddof=1)
                                    ),
                                )
                            ),
                            slope=b,
                        )
                else:
                    z, y = raw.T
                    record("empirical", average(y))
                    record(
                        "three_nearest",
                        np.array([three_nearest(raw, v) for v in x]),
                    )
                    b, a = np.polyfit(z, y, 1)
                    residual = y - (a + b * z)
                    record(
                        "linear",
                        np.array([average(a + b * v + residual) for v in x]),
                    )
                for variant, step in product(("primary", "challenger"), STEPS):
                    options = (
                        [("uk_gan", 0, b) for b in SLOPES]
                        if src == "uk"
                        else [("gan_unconditional", 0, 0), ("gan_conditional", 0.05, 0)]
                    )
                    if src != "uk" and variant == "primary" and step == 3000:
                        options.extend(
                            [("gan_conditional", 0.01, 0), ("gan_conditional", 0.20, 0)]
                        )
                    for method, mass, b in options:
                        estimates = []
                        for seed in SEEDS:
                            pairs = archives[variant, seed, step]
                            if src == "uk":
                                shift = b * (x - UK_BASELINE)
                                stats = np.array(
                                    [average(pairs[:, 0] + v) for v in shift]
                                )
                            elif mass:
                                stats = conditional(pairs, x, mass)
                            else:
                                stats = average(pairs[:, 1])
                            estimates.append(stats)
                            record(method, stats, variant, str(seed), step, mass, b)
                        record(
                            method,
                            np.mean(estimates, axis=0),
                            variant,
                            "both",
                            step,
                            mass,
                            b,
                        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    csv_file(forecast(), "forecasts.csv", p.parse_args().write)

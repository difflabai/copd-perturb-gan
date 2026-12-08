"""Test walking-only fits and source-only spread adjustment on external outcomes."""

import argparse

import numpy as np
import pandas as pd
from scipy.special import ndtr

from fit import source_values
from source import HERE, table


def samples(arm, method, step, rescale):
    raw, digest = source_values(arm)
    samples = []
    for seed in [22, 251]:
        with np.load(HERE / "weights" / f"{arm}-{method}-{seed}.npz") as state:
            assert str(state["input_sha256"]) == digest and str(state["arm"]) == arm
            draw = (
                state[f"draws_{step}"][:, 0].astype(float) * state["sd"].ravel()[0]
                + state["mean"].ravel()[0]
            )
        if rescale:
            draw = (draw - draw.mean()) / draw.std() * raw[:, 0].std(ddof=1) + raw[
                :, 0
            ].mean()
        samples.append(draw)
        yield str(seed), draw
    yield "ensemble", np.concatenate(samples)


def crps(x, y):
    ordered = np.sort(x)
    ranks = 2 * np.arange(1, len(x) + 1) - len(x) - 1
    return np.abs(ordered[:, None] - y).mean() - (ordered @ ranks) / len(x) ** 2


def evaluate_arm(arm, trials, target, cross, rows, score):
    raw, _ = source_values(arm)
    data = raw[:, 0]
    trial_arm = "control" if arm == "sham" else "valve"
    tests = {"TRANSFORM": target[target.arm == trial_arm].walk_m.to_numpy()}
    if trial_arm == "valve":
        tests["crossover"] = cross.walk_m.to_numpy()
    obs = trials[trials.arm == trial_arm]

    def record(method, seed, step, x, adj, gaussian=False):
        mu = x.mean()
        sd = x.std(ddof=1)
        for name, y in tests.items():
            if gaussian:
                z = (y - mu) / sd
                c = sd * np.mean(
                    z * (2 * ndtr(z) - 1)
                    + 2 * np.exp(-z * z / 2) / np.sqrt(2 * np.pi)
                    - 1 / np.sqrt(np.pi)
                )
            else:
                c = crps(x, y)
            score.append((arm, method, seed, step, adj, name, len(y), mu, sd, c))
        for trial in obs.itertuples():
            if trial.outcome not in [
                "walk_ge25",
                "walk_ge26",
                "walk_gt26",
                "walk_ge54",
                "walk_mean",
                "walk_sd",
            ]:
                continue
            if trial.outcome in ["walk_mean", "walk_sd"]:
                val = mu if trial.outcome == "walk_mean" else sd
            else:
                cutoff = int(trial.outcome[-2:])
                val = (
                    ndtr((mu - cutoff) / sd)
                    if gaussian
                    else np.mean(x > cutoff if "_gt" in trial.outcome else x >= cutoff)
                )
            rows.append(
                (
                    arm,
                    method,
                    seed,
                    step,
                    adj,
                    trial.study,
                    trial.outcome,
                    val,
                    trial.observed,
                    abs(val - trial.observed),
                )
            )

    record("empirical", "source", 0, data, False)
    record("normal", "source", 0, data, False, True)
    for method in ["primary", "challenger"]:
        for step in [750, 1500, 3000]:
            for adj in [False, True]:
                for seed, x in samples(arm, method, step, adj):
                    record(method, seed, step, x, adj)


def run(write):
    trials = pd.read_csv(HERE / "external.csv").query("study != 'original_reprint'")
    target = pd.read_csv(HERE / "transform_walk.csv")
    cross = pd.read_csv(HERE / "crossover_walk.csv")
    rows = []
    score = []
    for arm in ["absent", "absent_walk", "nonpositive", "sham"]:
        evaluate_arm(arm, trials, target, cross, rows, score)
    table(
        pd.DataFrame(
            rows,
            columns=[
                "arm",
                "method",
                "seed",
                "updates",
                "adjusted",
                "study",
                "outcome",
                "forecast",
                "observed",
                "absolute_error",
            ],
        ),
        "spread_scores.csv",
        write,
    )
    table(
        pd.DataFrame(
            score,
            columns=[
                "arm",
                "method",
                "seed",
                "updates",
                "adjusted",
                "study",
                "ranked_observations",
                "forecast_mean",
                "forecast_sd",
                "mean_crps_m",
            ],
        ),
        "distribution_scores.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    run(p.parse_args().write)

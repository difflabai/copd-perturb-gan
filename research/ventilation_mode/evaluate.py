"""Score the committed forecasts against the paired clinical measurements."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from cohort import CHANGES, HERE, people, table
from predict import COMPARATORS
from scipy.stats import binomtest

PRIMARY = "primary_3000"


def score(cache, write):
    d = people(cache)
    f = pd.read_csv(HERE / "forecasts.csv")
    f = f.merge(
        d.reset_index(),
        on=["participant", "fold"],
        validate="many_to_one",
        suffixes=("_pred", ""),
    )
    walk, rise = f.walk_gain_m.ge(30), f.co2_rise_mmhg.ge(5)
    for name, event in [("walk", walk), ("rise", rise), ("joint", walk & ~rise)]:
        f["brier_" + name] = (f["p_" + name] - event) ** 2
    for change in CHANGES:
        f["mae_" + change] = abs(f[change + "_pred"] - f[change])
    metrics = [c for c in f if c.startswith(("brier_", "mae_"))]
    assert f.groupby("method").participant.nunique().eq(len(d)).all()
    table(f.groupby("method")[metrics].mean().reset_index(), "scores.csv", write)
    errors = f.pivot(index="participant", columns="method", values="brier_joint")
    assert not errors.isna().any().any()
    indices = np.random.default_rng(322).integers(len(d), size=(10000, len(d)))
    results = []
    for method in COMPARATORS:
        difference = (errors[method] - errors[PRIMARY]).to_numpy()
        interval = np.quantile(difference[indices].mean(axis=1), [0.025, 0.975])
        results.append([method, difference.mean(), *interval])
    table(
        pd.DataFrame(
            results, columns=["comparator", "brier_improvement", "low95", "high95"]
        ),
        "paired_scores.csv",
        write,
    )
    cells = []
    for walk_cut in [25, 30]:
        for gas_cut in [3, 5, 10]:
            gain = d.walk_gain_m.ge(walk_cut)
            rise = d.co2_rise_mmhg.ge(gas_cut)
            n_joint = int((gain & ~rise).sum())
            interval = binomtest(n_joint, len(d)).proportion_ci(method="wilson")
            cells.append(
                [
                    walk_cut,
                    gas_cut,
                    len(d),
                    n_joint,
                    (gain & rise).sum(),
                    (~gain & rise).sum(),
                    (~gain & ~rise).sum(),
                    *interval,
                ]
            )
    table(
        pd.DataFrame(
            cells,
            columns=[
                "walk_cut_m",
                "rise_cut_mmhg",
                "people",
                "walk_without_rise",
                "walk_with_rise",
                "no_walk_with_rise",
                "neither",
                "joint_low95",
                "joint_high95",
            ],
        ),
        "outcomes.csv",
        write,
    )
    d["oxygen_change"] = d.post_walk_oxygen - d.walk_oxygen
    d["cat_improvement"] = d.cat - d.post_cat
    table(d.reset_index(), "paired.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    score(args.cache, args.write)

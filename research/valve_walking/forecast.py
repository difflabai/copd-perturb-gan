"""Freeze UK predictions before scoring other valve cohorts."""

import argparse

import numpy as np
import pandas as pd
from scipy.stats import norm

from fit import source_values
from source import HERE, table

ARMS = ("all", "absent", "nonpositive", "sham")
CUTS = {
    "walk_ge25": (0, 25, False),
    "walk_ge26": (0, 26, False),
    "walk_gt26": (0, 26, True),
    "walk_ge54": (0, 54, False),
    "sgrq_ge4": (1, 4, False),
    "sgrq_gt4": (1, 4, True),
}


def summaries(x):
    out = {"walk_mean": x[:, 0].mean(), "walk_sd": x[:, 0].std(ddof=1)}
    for label, (j, thr, strict) in CUTS.items():
        if j < x.shape[1]:
            out[label] = np.mean(x[:, j] > thr if strict else x[:, j] >= thr)
    if x.shape[1] == 2:
        out["sgrq_mean"] = x[:, 1].mean()
        out["sgrq_sd"] = x[:, 1].std(ddof=1)
        out["joint_gt26_gt4"] = np.mean((x[:, 0] > 26) & (x[:, 1] > 4))
    return out


def forecasts(write):
    rows = []
    for arm in ARMS:
        raw, digest = source_values(arm)

        def add(method, seed, updates, values, arm=arm):
            rows.extend([(arm, method, seed, updates, k, v) for k, v in values.items()])

        emp = summaries(raw)
        add("empirical", "source", 0, emp)
        normal = {k: v for k, v in emp.items() if k.endswith(("_mean", "_sd"))}
        for key, (j, thr, _) in CUTS.items():
            if j < raw.shape[1]:
                normal[key] = norm.sf(
                    thr, loc=raw[:, j].mean(), scale=raw[:, j].std(ddof=1)
                )
        add("normal", "source", 0, normal)
        for method in ["primary", "challenger"]:
            for stage in [750, 1500, 3000]:
                pooled = []
                for seed in [22, 251]:
                    with np.load(HERE / "weights" / f"{arm}-{method}-{seed}.npz") as f:
                        assert str(f["arm"]) == arm and str(f["input_sha256"]) == digest
                        x = f[f"draws_{stage}"].astype(float) * f["sd"] + f["mean"]
                    add(method, str(seed), stage, summaries(x))
                    pooled.append(x)
                add(method, "ensemble", stage, summaries(np.concatenate(pooled)))
    table(
        pd.DataFrame(
            rows, columns=["arm", "method", "seed", "updates", "outcome", "forecast"]
        ),
        "forecasts.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    forecasts(p.parse_args().write)

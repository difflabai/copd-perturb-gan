"""Render the day-three mortality counts and adjusted treatment associations."""

import argparse
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from cohort import HERE
from scipy.stats import binomtest

matplotlib.use("Agg")
from matplotlib import pyplot as plt

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    landmark = (
        pd.read_csv(HERE / "landmark.csv")
        .query("outcome == 'death'")
        .set_index("cohort")
    )
    associations = pd.read_csv(HERE / "associations.csv").set_index("group")
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.4), layout="constrained")
    for ax in axes:
        ax.set_axisbelow(True)
        ax.grid(axis="x", alpha=0.22)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(axis="y", length=0)
        ax.margins(y=0.28)
    ax = axes[0]
    for j, key in enumerate(["development", "Kameda"]):
        row = landmark.loc[key]
        for offset, status, color in [
            (0.14, "delayed", "#944527"),
            (-0.14, "early", "#256577"),
        ]:
            count, n = int(row[status + "_events"]), int(row[status + "_n"])
            pct = 100 * count / n
            bounds = 100 * np.array(binomtest(count, n).proportion_ci(method="wilson"))
            ax.errorbar(
                pct,
                1 - j + offset,
                xerr=[[pct - bounds[0]], [bounds[1] - pct]],
                fmt="o",
                color=color,
                capsize=3,
                label=(
                    {
                        "early": "Stable by day 3",
                        "delayed": "No stability recorded by day 3",
                    }[status]
                    if j == 0
                    else None
                ),
            )
    ax.set(
        yticks=[0, 1],
        yticklabels=["Kameda", "Other four\nhospitals"],
        xlim=(-0.5, 16),
        xlabel="Subsequent in-hospital deaths per 100",
        title="Patients still hospitalized after day three",
    )
    ax.legend(loc="upper left", bbox_to_anchor=(0, -0.23), frameon=False, fontsize=9)
    ax = axes[1]
    for y, group in enumerate(["wheeze", "no_wheeze", "all"]):
        row = associations.loc[group] * 100
        ax.errorbar(
            row.difference,
            y,
            xerr=[[row.difference - row.lo], [row.hi - row.difference]],
            fmt="o",
            color="#354361",
            capsize=3,
        )
    ax.axvline(0, color="0.55", linewidth=1)
    ax.set(
        yticks=[0, 1, 2],
        yticklabels=["Wheeze", "No wheeze", "All patients"],
        xlim=(-23, 22),
        xlabel="Difference per 100 patients\n(steroid use minus no use, 95% interval)",
        title="Documented stability by day three",
    )
    fig.savefig(args.output, dpi=160, facecolor="white")

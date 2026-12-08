"""Plot the two patient-reported changes for each participant with both assessments."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from source import ARMS, HERE


def plot(path):
    frame = pd.read_csv(HERE / "observations.csv")
    fig, axes = plt.subplots(
        1, 2, figsize=(9, 4.8), sharex=True, sharey=True, layout="constrained"
    )
    for ax, arm, label, color in zip(
        axes, ARMS, ("Chlorhexidine", "Placebo"), ("#006959", "#6b478e")
    ):
        group = frame.loc[frame.arm.eq(arm)].dropna(subset=["total", "diary"])
        ax.axvline(4, linewidth=1, linestyle="--", color="#666666")
        ax.axhline(1, linewidth=1, linestyle="--", color="#666666")
        ax.scatter(
            group.total,
            group.diary,
            color=color,
            s=36,
            alpha=0.85,
            edgecolor="white",
            linewidth=0.5,
        )
        ax.set_title(
            f"{label}  ·  {len(group)} paired records", loc="left", fontsize=12
        )
        ax.spines[["right", "top"]].set_visible(False)
        ax.set(
            xlim=(-25, 25),
            ylim=(-5.4, 5.4),
            xticks=[-20, -10, 0, 10, 20],
            yticks=[-4, -2, 0, 2, 4],
        )
    axes[0].set_ylabel("Improvement in daily symptoms (BCSS points)")
    fig.supxlabel("Improvement in respiratory health status (SGRQ points)", fontsize=11)
    fig.suptitle("Eight-week change reported by each participant", fontsize=15)
    fig.savefig(path, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    plot(parser.parse_args().output)

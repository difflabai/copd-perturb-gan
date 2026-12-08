"""Plot randomized symptom contrasts and the held-out value of drug selection."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from source import HERE


def intervals(ax, table, columns, labels, color):
    point, low, high = (100 * table[c].to_numpy() for c in columns)
    y = range(len(point))
    ax.axvline(0, color="#999", linewidth=1)
    ax.errorbar(
        point, y, xerr=[point - low, high - point], fmt="o", color=color, capsize=4
    )
    ax.set_yticks(list(y), labels)
    ax.invert_yaxis()
    ax.set_ylim(len(point) - 0.55, -0.65)
    ax.set_xlim(-65, 65)
    ax.set_xticks([-60, -30, 0, 30, 60])
    ax.grid(axis="x", color="#e3e6e9", linewidth=0.7)
    ax.set_axisbelow(True)
    ax.spines[["right", "top", "left"]].set_visible(False)


def plot(output):
    effects = (
        pd.read_csv(HERE / "effects.csv")
        .query("cohort=='randomized'")
        .set_index("endpoint")
    )
    resolution = (
        pd.read_csv(HERE / "resolution.csv")
        .query("cohort=='randomized' and endpoint=='clear'")
        .iloc[0]
    )
    # Put all symptom estimates on the same AMB minus NAC axis.
    out = pd.DataFrame(
        [
            [resolution.AMB_minus_NAC, resolution.lo, resolution.hi],
            *[
                [
                    -effects.at[k, "NAC_minus_AMB"],
                    -effects.at[k, "hi"],
                    -effects.at[k, "lo"],
                ]
                for k in ["cough_success", "cat_success", "success"]
            ],
        ],
        columns=["estimate", "lo", "hi"],
    )
    fig, axes = plt.subplots(2, 1, figsize=(8.0, 6.1))
    fig.subplots_adjust(left=0.34, right=0.95, top=0.90, bottom=0.09, hspace=0.95)
    axes[0].set_title(
        "Symptoms after discharge · 52 randomized patients", loc="left", fontsize=13
    )
    intervals(
        axes[0],
        out,
        ["estimate", "lo", "hi"],
        [
            "No cough at day 15*",
            "Cough improved",
            "COPD health status improved",
            "Both improved",
        ],
        "#236a68",
    )
    axes[0].set_xlabel("Ambroxol minus acetylcysteine (percentage points)")
    p = (
        pd.read_csv(HERE / "paired.csv")
        .set_index("reference")
        .loc[["all_AMB", "all_NAC", "logistic"]]
    )
    axes[1].set_title("Choosing a drug · 26 held-out patients", loc="left", fontsize=13)
    intervals(
        axes[1],
        p,
        ["primary_minus_reference", "lo", "hi"],
        ["Always ambroxol", "Always acetylcysteine", "Logistic regression choice"],
        "#a5512b",
    )
    axes[1].set_xlabel(
        "ParticleGAN minus each alternative for joint improvement (percentage points)"
    )
    fig.text(
        0.04, 0.963, "Points show differences and bars show 95% intervals.", fontsize=10
    )
    fig.text(
        0.04,
        0.005,
        "* Exploratory outcome. Cough was assessed at day 15 and health status at day 30.",
        fontsize=9,
    )
    fig.savefig(output, dpi=140)
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    plot(p.parse_args().output)

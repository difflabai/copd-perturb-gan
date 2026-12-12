"""Draw the exposure comparison and the six disease contrasts from aggregate data."""

from pathlib import Path

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter

HERE = Path(__file__).resolve().parent
ink = "#10283f"
blue = "#145695"
green = "#087460"
muted = "#53697b"
grid = "#d6e1e4"


def draw():
    plt.rcParams.update(
        {"font.family": "DejaVu Sans", "font.size": 12, "text.color": ink}
    )
    fig = plt.figure(figsize=(13.2, 7.4), dpi=150, facecolor="#fcfdfd")
    arr = pd.read_csv(HERE / "contrasts.csv")
    lung = pd.read_csv(HERE / "confirmation.csv")
    visits = pd.read_csv(HERE / "visits.csv")
    p = visits[visits.visit == "average"].set_index("method")
    e = arr[arr.comparison == "current_vs_former"].set_index("method")
    methods = [
        "CYP1B1",
        "smoke_panel",
        "landmarks_bronchial_smoke",
        "landmarks_separate",
        "landmarks_direct",
    ]
    desc = ["CYP1B1", "Smoke markers", "Smoke contrast", "ParticleGAN", "Basal mean"]
    fig.text(
        0.043,
        0.931,
        "Smoke markers tracked quitting better than the COPD score",
        fontsize=20,
        weight="bold",
    )
    fig.text(
        0.044,
        0.871,
        "Airway RNA after quitting and in separate groups of smokers. ParticleGAN learned from cultured basal cells.",
        color=muted,
        fontsize=13,
    )
    fig.text(0.043, 0.766, "1   After quitting", size=16, weight="bold")
    fig.text(0.043, 0.715, "Nasal score fell in this many of 8 people", color=muted)
    fig.text(0.043, 0.645, "Score", color=muted)
    fig.text(0.325, 0.645, "Lower", ha="right", color=muted)
    fig.text(0.441, 0.645, "Order¹", ha="right", color=muted)
    for i, (k, n) in enumerate(zip(methods, desc, strict=True)):
        y = 0.573 - i * 0.078
        col = blue if k == "landmarks_separate" else green if i < 3 else ink
        fig.text(0.043, y, n, color=col, weight="bold", size=12)
        fig.text(
            0.325,
            y,
            f"{p.at[k, 'decrease']:.0f} / 8",
            ha="right",
            color=col,
            weight="bold",
        )
        fig.text(
            0.441, y, f"{e.at[k, 'auc']:.0%}", ha="right", color=col, weight="bold"
        )
    fig.text(
        0.043,
        0.155,
        "¹ How often a current smoker scored higher than a",
        color=muted,
        size=10.5,
    )
    fig.text(
        0.043,
        0.122,
        "former smoker in a separate group of 83 people.",
        color=muted,
        size=10.5,
    )
    fig.add_artist(
        mpl.lines.Line2D(
            [0.474, 0.474],
            [0.116, 0.787],
            transform=fig.transFigure,
            color=grid,
            lw=1.2,
        )
    )
    fig.text(0.504, 0.766, "2   Within smoking groups", size=16, weight="bold")
    fig.text(
        0.504, 0.715, "How often did the person with COPD score higher?", color=muted
    )
    f = lung[
        (lung.method == "landmarks_separate")
        & (lung.analysis == "primary")
        & lung.comparison.str.startswith("copd_among_")
    ]
    f = f.set_index(["study", "comparison"], verify_integrity=True)
    use = [
        (study, "copd_among_" + s)
        for s in ["current", "former"]
        for study in ["original", "without_followup", "small_" + s]
    ]
    q = f.loc[use]
    rows = np.array([6, 5, 4, 2.4, 1.4, 0.4])
    ax = fig.add_axes([0.681, 0.243, 0.258, 0.404], facecolor="none")
    ax.set_xlim(0, 1)
    ax.set_ylim(-0.17, 6.7)
    for side in ax.spines.values():
        side.set_visible(False)
    ax.set_yticks([])
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.tick_params(axis="x", length=0, colors=muted, labelsize=10)
    ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.grid(axis="x", color=grid, linewidth=0.8)
    ax.axvline(0.5, color=muted, ls="--", lw=1.4)
    for y, which, row, col in zip(
        rows,
        ["Follow-up", "No follow-up", "Small airway"] * 2,
        q.itertuples(),
        [blue] * 3 + [green] * 3,
        strict=True,
    ):
        count = row.first + row.second
        ax.text(
            -0.065,
            y,
            f"{which}  ({count})",
            ha="right",
            va="center",
            size=10.5,
            color=ink,
        )
        ax.plot([row.low, row.high], [y, y], lw=2.3, color=col, solid_capstyle="round")
        ax.plot(row.auc, y, marker="o", mec="white", ms=9, mfc=col)
        ax.text(
            1.03,
            y,
            f"{row.auc:.0%}",
            ha="left",
            va="center",
            color=col,
            weight="bold",
            size=11,
        )
    fig.text(0.505, 0.655, "Current smokers", color=blue, weight="bold", size=11)
    fig.text(0.505, 0.445, "Former smokers", color=green, weight="bold", size=11)
    fig.text(
        0.504,
        0.155,
        "Dots show pairwise ordering. Bars show 95% bootstrap intervals.",
        color=muted,
        size=10.5,
    )
    fig.text(
        0.504,
        0.122,
        "50% is chance. Counts in parentheses are participants.",
        color=muted,
        size=10.5,
    )
    fig.text(
        0.043,
        0.044,
        "GSE83364  ·  GSE7895  ·  GSE37147  ·  GSE11784  ·  GSE56341        |        ParticleGAN 0.18.0  /  ALZ Unified v17",
        size=10.4,
        color=muted,
    )
    fig.savefig(HERE / "airway.png")
    plt.close(fig)


if __name__ == "__main__":
    draw()

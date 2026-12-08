"""Compare measured and predicted drug-induced airway current for each held-out donor."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent
DRUGS = ["ivacaftor", "GLPG1837", "icenticaftor"]


def figure():
    measured = pd.read_csv(HERE.parent / "measured.csv")
    shared = pd.read_csv(HERE.parent / "forecasts.csv").query(
        "method=='primary' and updates==3000"
    )
    separate = pd.read_csv(HERE / "forecasts.csv").query(
        "method=='primary' and updates==3000"
    )
    fig, axes = plt.subplots(1, 4, figsize=(11.8, 4.0), sharey=True)
    for ax, (donor, frame) in zip(axes, measured.groupby("donor")):
        m = frame.set_index("drug").loc[DRUGS]
        obs = m.current - m.vehicle
        y = np.arange(3)
        ax.barh(y, obs, color="#afc8c5", height=0.48, zorder=2)
        for d, sign, color, marker in [
            (shared, -0.10, "#284c6e", "o"),
            (separate, 0.10, "#9d421d", "D"),
        ]:
            f = d[d.donor == donor].set_index("drug").loc[DRUGS]
            ax.scatter(
                f.predicted_increment,
                y + sign,
                c=color,
                marker=marker,
                s=40,
                edgecolor="white",
                lw=0.6,
                zorder=3,
            )
        ax.axvline(0, color="#58656e", lw=0.8)
        ax.set_title(donor, weight="bold")
        ax.set_yticks(y, ["Ivacaftor", "GLPG1837", "Icenticaftor"])
        ax.spines[["right", "top", "left"]].set_visible(False)
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="x", alpha=0.15)
        ax.set_axisbelow(True)
    axes[0].invert_yaxis()
    values = np.r_[
        measured.current - measured.vehicle,
        shared.predicted_increment,
        separate.predicted_increment,
    ]
    lo = np.floor((min(values) - 1) / 5) * 5
    hi = np.ceil((max(values) + 1) / 5) * 5
    for ax in axes:
        ax.set_xlim(lo, hi)
    fig.supxlabel(
        "Change in stimulated airway current over vehicle (µA/cm²)", y=0.18, fontsize=11
    )
    fig.legend(
        handles=[
            Line2D([], [], color="#afc8c5", lw=8, label="Measured"),
            Line2D(
                [], [], marker="o", ls="none", color="#284c6e", label="Shared model"
            ),
            Line2D(
                [],
                [],
                marker="D",
                ls="none",
                color="#9d421d",
                label="Separate drug models",
            ),
        ],
        loc="lower center",
        ncol=3,
        frameon=False,
    )
    fig.subplots_adjust(left=0.095, right=0.985, top=0.87, bottom=0.34, wspace=0.13)
    fig.savefig(HERE / "drug_forecasts.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    figure()

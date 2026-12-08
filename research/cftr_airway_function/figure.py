"""Compare measured currents and archived predictions on the same functional scale."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

from sources import DRUGS, HERE


def plot():
    d = pd.read_csv(HERE / "measured.csv")
    d["increment"] = d.current - d.vehicle
    f = pd.read_csv(HERE / "forecasts.csv").query("method=='primary' and updates==3000")
    combined = d.merge(f, on=["donor", "drug", "vehicle"])
    picks = (
        pd.read_csv(HERE / "donor_choices.csv")
        .query("method=='primary' and updates==3000")
        .set_index("donor")
        .selected
    )
    fig, ax = plt.subplots(2, 1, figsize=(8.7, 6.4), sharex=True)
    fig.subplots_adjust(left=0.18, right=0.97, bottom=0.135, top=0.83, hspace=0.62)
    colors = ["#375f96", "#ad532d", "#218070"]
    for a, measure, title in zip(
        ax,
        ["increment", "predicted_increment"],
        ["Measured in drug-treated airway cells", "Predicted with that donor held out"],
    ):
        for i, donor in enumerate(sorted(d.donor.unique())):
            g = combined[combined.donor == donor].set_index("drug")
            for j, (drug, color, symbol) in enumerate(
                zip(DRUGS, colors, ["o", "s", "^"])
            ):
                a.scatter(
                    g.at[drug, measure],
                    i + (j - 1) * 0.18,
                    s=54,
                    color=color,
                    marker=symbol,
                    edgecolors="none",
                    zorder=4,
                )
                if drug == picks[donor]:
                    a.scatter(
                        g.at[drug, measure],
                        i + (j - 1) * 0.18,
                        s=150,
                        facecolors="none",
                        edgecolors="#282828",
                        linewidths=0.8,
                        zorder=3,
                    )
        a.set(
            yticks=range(4),
            yticklabels=["Donor 4", "Donor 5", "Donor 6", "Donor 7"],
            ylim=(3.55, -0.55),
        )
        a.axvline(0, color="#666666", lw=0.9)
        a.grid(axis="y", color="#ededed")
        a.set_title(title, loc="left", weight="bold", fontsize=12, pad=7)
        a.spines[["top", "right", "left"]].set_visible(False)
        a.tick_params(axis="y", length=0)
    ax[-1].set(
        xlim=(-8, 14),
        xticks=np.arange(-8, 15, 2),
        xlabel="Change in stimulated airway current versus vehicle (µA/cm²)",
    )
    fig.legend(
        handles=[
            Line2D([], [], marker=s, linestyle="", color=c, label=n)
            for s, c, n in zip(
                ["o", "s", "^"], colors, ["Ivacaftor", "GLPG1837", "Icenticaftor"]
            )
        ]
        + [
            Line2D(
                [],
                [],
                marker="o",
                linestyle="",
                markerfacecolor="none",
                color="#282828",
                label="Model's choice",
            )
        ],
        loc="upper center",
        bbox_to_anchor=(0.54, 0.96),
        ncol=4,
        frameon=False,
    )
    fig.savefig(HERE / "airway_currents.png", dpi=155)
    plt.close(fig)


if __name__ == "__main__":
    plot()

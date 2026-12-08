"""Plot the forecasts against the independent trial's published CASA-Q intervals."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from registry import CASA, HERE


def plot():
    observed = pd.read_csv(HERE / "target.csv").set_index("endpoint").loc[CASA]
    pred = pd.read_csv(HERE / "forecasts.csv")
    model = (
        pred.query("method=='primary' and step==3000").set_index("endpoint").loc[CASA]
    )
    direct = pred.query("method=='source_300'").set_index("endpoint").loc[CASA]
    y = np.arange(len(CASA))[::-1]
    fig, ax = plt.subplots(figsize=(7.8, 3.6), layout="constrained")
    ax.axvline(0, color="0.6", lw=1)
    point = observed.registered_effect.to_numpy()
    ax.errorbar(
        point,
        y,
        xerr=np.vstack([point - observed.ci_lower, observed.ci_upper - point]),
        fmt="o",
        c="#202936",
        capsize=4,
        label="Independent trial (80% interval)",
        lw=1.8,
    )
    ax.scatter(
        model.forecast,
        y + 0.14,
        marker="D",
        s=32,
        c="#007971",
        label="ParticleGAN",
        zorder=3,
    )
    ax.scatter(
        direct.forecast,
        y - 0.14,
        marker="s",
        s=32,
        c="#bb4f14",
        label="Same-dose source",
        zorder=3,
    )
    ax.set_yticks(
        y, ["Cough symptoms", "Sputum symptoms", "Cough impact", "Sputum impact"]
    )
    ax.set_ylim(-0.5, 3.6)
    ax.set_xlabel(
        "Drug minus placebo at week 12 (CASA-Q points, higher favors icenticaftor)"
    )
    ax.set_title(
        "How well did the larger trial predict cough and sputum relief?",
        loc="left",
        fontweight="bold",
    )
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.legend(
        loc="upper left", bbox_to_anchor=(0, -0.25), ncols=3, frameon=False, fontsize=9
    )
    fig.savefig(HERE / "symptom_forecasts.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    plot()

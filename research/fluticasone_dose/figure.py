"""Plot the two randomized comparisons beside the frozen replicate forecasts."""

import argparse
from pathlib import Path

import matplotlib
import pandas as pd
from trial import DEV, ENDPOINTS, HELD, HERE

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def render(path):
    rows = pd.read_csv(HERE / "trial_differences.csv").set_index(
        ["higher_dose", "lower_dose", "outcome", "trial"]
    )
    pooled = pd.read_csv(HERE / "pooled_differences.csv").set_index(
        ["higher_dose", "lower_dose", "outcome"]
    )
    forecast = (
        pd.read_csv(HERE / "held_contrasts.csv")
        .query("method=='primary_3000'")
        .set_index(["higher_dose", "lower_dose", "endpoint"])
    )
    fig, axes = plt.subplots(1, 2, figsize=(10, 5.1), sharey=True)
    fig.subplots_adjust(left=0.21, right=0.97, top=0.75, bottom=0.17, wspace=0.18)
    fig.text(
        0.035,
        0.935,
        "Fluticasone dose, flare-ups and serious pneumonia",
        fontsize=17,
        fontweight="bold",
    )
    fig.text(
        0.035,
        0.875,
        "Difference in people with an event per 100 treated. Left of zero favors the higher dose.",
        fontsize=11,
    )
    for ax, endpoint, title, limits in zip(
        axes,
        ENDPOINTS,
        ["Moderate or severe flare-up", "Serious pneumonia"],
        [(-31, 17), (-5, 5)],
        strict=True,
    ):
        ax.axvline(0, color="#9a9fa3", lw=1)
        ax.set_xlim(*limits)
        ax.set_title(title, loc="left", fontsize=12, fontweight="bold")
        for offset, (hi, lo) in [(5, (100, 0)), (0, (200, 100))]:
            key = (hi, lo, endpoint)
            for shift, g, col in [
                (2, rows.loc[(*key, DEV)], "#346777"),
                (1, rows.loc[(*key, HELD)], "#346777"),
                (0, pooled.loc[key], "#193e50"),
            ]:
                ax.hlines(offset + shift, 100 * g.lo95, 100 * g.hi95, color=col, lw=1.7)
                ax.plot(100 * g.difference, offset + shift, "o", color=col, ms=6)
            ax.plot(
                100 * forecast.loc[key, "predicted"],
                offset - 1,
                marker="D",
                mfc="white",
                mec="#b25a27",
                mew=1.8,
            )
        ax.grid(axis="x", color="#e8ebed", lw=0.6)
        ax.set_axisbelow(True)
        ax.spines[["top", "left", "right"]].set_visible(False)
        ax.set_xlabel("Difference per 100 people")
        ax.tick_params(axis="y", length=0)
    ticks = [8, 7, 6, 5, 4, 3, 2, 1, 0, -1]
    labels = [
        "100 µg vs VI alone",
        "First trial",
        "Second trial",
        "Pooled",
        "ParticleGAN forecast",
        "200 µg vs 100 µg",
        "First trial",
        "Second trial",
        "Pooled",
        "ParticleGAN forecast",
    ]
    axes[0].set_yticks(ticks, labels=labels)
    for i in (0, 5):
        axes[0].get_yticklabels()[i].set_fontweight("bold")
    axes[0].set_ylim(-1.65, 8.45)
    fig.text(
        0.035,
        0.04,
        "Lines show 95% intervals. The forecast used the first trial only. All groups received vilanterol (VI).",
        fontsize=10,
        color="#454b52",
    )
    fig.savefig(path, dpi=150, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("path", type=Path)
    render(p.parse_args().path)

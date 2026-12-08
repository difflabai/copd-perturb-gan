"""Draw the held participant forecasts and randomized airway marker estimates."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from data import HERE


def plot(output):
    actual = pd.read_csv(HERE / "measured_changes.csv", dtype={"id": str})
    frozen = pd.read_csv(HERE / "forecasts.csv", dtype={"id": str})
    paired = actual[actual.visit.eq("post")].merge(frozen, on="id", validate="1:1")
    predicted = np.where(
        paired.arm.eq("NR"), paired.primary_3000_NR, paired.primary_3000_Placebo
    )
    effects = pd.read_csv(HERE / "treatment.csv")
    nasal = effects.query(
        "cohort == 'COPD' and model == 'change' and metric == 'CXCL8'"
    )
    sputum = pd.read_csv(HERE / "published.csv").query("source == 'main report'")

    fig, (left, right) = plt.subplots(1, 2, figsize=(10.2, 4.8), layout="constrained")
    colors = {"NR": "#176766", "Placebo": "#a65328"}
    for arm, color in colors.items():
        group = paired.arm.eq(arm)
        left.scatter(
            predicted[group] - paired.loc[group, "baseline"],
            paired.loc[group, "delta"],
            color=color,
            alpha=0.8,
            label=f"{arm} (n = {group.sum()})",
            s=31,
        )
    bounds = np.array([-6, 6])
    left.plot(bounds, bounds, ls=":", color="#777777", lw=1, label="Perfect prediction")
    left.axhline(0, color="#dddddd", zorder=0)
    left.axvline(0, color="#dddddd", zorder=0)
    left.set(
        xlim=bounds,
        ylim=bounds,
        aspect="equal",
        xlabel="Predicted change (log₂ units)",
        ylabel="Measured change (log₂ units)",
    )
    left.set_title("Nasal CXCL8 change at six weeks", fontsize=12, loc="left")
    left.legend(fontsize=8, frameon=False)

    for row in nasal.itertuples():
        y = 3 if row.visit == "post" else 0.8
        right.errorbar(
            row.ratio,
            y,
            xerr=[[row.ratio - row.ratio_low], [row.ratio_high - row.ratio]],
            fmt="o",
            color="#176766",
            capsize=4,
        )
    for row in sputum.itertuples():
        y = 2.25 if row.week == 6 else 0.05
        ratio, lo, hi = 1 + np.array([row.difference, row.lower95, row.upper95]) / 100
        right.errorbar(
            ratio,
            y,
            xerr=[[ratio - lo], [hi - ratio]],
            fmt="s",
            color="#5e5699",
            capsize=4,
        )
    right.axvline(1, ls=":", color="#777777", lw=1)
    right.axhline(1.55, color="#eeeeee")
    right.set(
        xscale="log",
        xlim=(0.115, 2.8),
        ylim=(-0.45, 3.55),
        xlabel="NR / placebo ratio (95% CI)",
    )
    right.set_xticks([0.125, 0.25, 0.5, 1, 2], ["⅛", "¼", "½", "1", "2"])
    right.minorticks_off()
    right.set_yticks(
        [3, 2.25, 0.8, 0.05],
        [
            "6 wk  ·  Nasal RNA",
            "Sputum protein",
            "18 wk  ·  Nasal RNA",
            "Sputum protein",
        ],
    )
    right.set_title("Randomized treatment estimates", fontsize=12, loc="left")
    for ax in (left, right):
        ax.spines[["right", "top"]].set_visible(False)
    fig.savefig(output, dpi=155)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", type=Path, default=HERE / "airway.png")
    plot(parser.parse_args().output)

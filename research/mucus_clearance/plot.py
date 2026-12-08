"""Draw the donor eligibility audit and independent mucus-transport comparison."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from source import HEALTHY, HERE


def main():
    donors = pd.read_csv(HERE / "donor_outcomes.csv")
    scores = pd.read_csv(HERE / "external_function_scores.csv")
    scores = scores[scores.source == "bead_velocity"]
    fitted = scores.query("setting=='primary' and seed=='both' and step==3000").iloc[0]
    fig, (left, right) = plt.subplots(
        1,
        2,
        figsize=(10, 4.1),
        layout="constrained",
        gridspec_kw={"width_ratios": [1.13, 1]},
    )
    ink, teal = "#26394b", "#087d76"
    left.axvspan(0, HEALTHY / 2, color="#e9eff3")
    left.axvline(HEALTHY / 2, color="#83929b", ls="--", lw=1)
    for i, d in enumerate(donors.itertuples()):
        measured = np.isfinite(d.best_gain)
        response = measured and d.best_gain >= 1
        left.scatter(
            d.baseline_current,
            i,
            s=65,
            marker="o" if measured else "s",
            color=teal if response else "white",
            edgecolor=teal if response else ink,
            zorder=3,
        )
        label = f"+{d.best_gain:.2f}" if measured else "untested"
        left.annotate(
            label,
            (d.baseline_current, i),
            xytext=(8, 0),
            textcoords="offset points",
            va="center",
            fontsize=9,
            color=ink,
        )
    left.set(
        title="Which donors would the cutoff keep?",
        xlabel="Untreated stimulated current (µA/cm²)",
        yticks=range(7),
        yticklabels=donors.donor,
        xlim=(0, 21),
        ylim=(6.65, -0.77),
    )
    left.set_xticks([0, 4, 8, 12, 16, 20])
    methods = [
        scores.query("method=='no_change'").prediction.iloc[0],
        scores.query("method=='median'").prediction.iloc[0],
        scores.query("method=='empirical'").prediction.iloc[0],
        fitted.prediction,
        fitted.observed,
    ]
    right.set(
        yticks=range(5),
        yticklabels=[
            "No change",
            "Source median",
            "Source mean",
            "ParticleGAN",
            "Independent figure",
        ],
        ylim=(4.7, -0.65),
        xlim=(-0.12, 3.5),
        title="How much faster did mucus beads move?",
        xlabel="Ivacaftor gain at the target (µm/s)",
    )
    for i, v in enumerate(methods):
        if i == 4:
            right.hlines(
                i,
                fitted.reweighting_low,
                fitted.reweighting_high,
                color=teal,
                lw=3,
                zorder=2,
            )
        color = teal if i == 4 else ink
        right.scatter(v, i, s=63, color=color, zorder=3)
        right.annotate(
            f"{v:.2f}",
            (v, i),
            xytext=(0, 9) if i == 4 else (8, 0),
            va="bottom" if i == 4 else "center",
            ha="center" if i == 4 else "left",
            textcoords="offset points",
            color=color,
            fontsize=9,
        )
    for ax in (left, right):
        ax.spines[["top", "left", "right"]].set_visible(False)
        ax.spines["bottom"].set_color("#a7b1b9")
        ax.tick_params(axis="both", length=0, labelsize=9, pad=5)
        ax.grid(axis="x", color="#cfd7dc", alpha=0.5)
        ax.set_axisbelow(True)
        title = ax.get_title()
        ax.set_title("")
        ax.set_title(title, loc="left", fontsize=11, weight="bold", color=ink, pad=12)
    fig.savefig(HERE / "donors_transport.png", dpi=165)
    plt.close(fig)


if __name__ == "__main__":
    main()

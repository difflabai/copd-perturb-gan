"""Plot randomized contrasts and the assumptions that change the COPD result."""

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import PercentFormatter
from score import ROOT


def main():
    scores = json.loads((ROOT / "scores.json").read_text())
    sens = json.loads((ROOT / "borrowing.json").read_text())
    fig, (left, right) = plt.subplots(
        1, 2, figsize=(11.4, 4.6), gridspec_kw={"width_ratios": [1, 1.2]}
    )
    fig.subplots_adjust(left=0.16, right=0.98, top=0.77, bottom=0.21, wspace=0.4)
    fig.suptitle(
        "Initial respiratory support in acidotic COPD exacerbations",
        x=0.03,
        y=0.97,
        ha="left",
        fontsize=18,
        fontweight="bold",
    )
    left.set_title("Randomized COPD outcomes", loc="left", fontsize=13, pad=10)
    intervals = [
        scores["independent"]["china_rd"],
        scores["independent"]["greece_rd"],
        scores["transport"]["folds"]["copd"]["risk_difference"],
    ]
    for y, (mid, lo, hi) in enumerate(intervals[::-1]):
        color = "#157474" if y else "#9c4c22"
        left.errorbar(
            mid * 100,
            y,
            xerr=np.array([[mid - lo], [hi - mid]]) * 100,
            fmt="o",
            color=color,
            capsize=4,
            lw=2,
        )
    left.axvline(0, color="#667781", lw=1, ls="--")
    left.set(
        ylim=(-0.65, 2.65),
        xlim=(-22, 26),
        xlabel="High-flow minus mask risk (percentage points)",
    )
    left.set_yticks(
        [2, 1, 0],
        [
            "China\nSwitch or intubation",
            "Greece\nSwitch or intubation",
            "Brazil\nIntubation or death",
        ],
    )
    right.set_title("Borrowing from other syndromes", loc="left", fontsize=13, pad=10)
    for obj, label, color, marker in [
        (sens["primary"], "All four external groups", "#157474", "o"),
        (sens["omit"]["pulmonary_edema"], "Omit pulmonary edema", "#9c4c22", "s"),
    ]:
        values = obj["probability_by_percent_weight"]
        right.plot(
            np.linspace(0, 1, len(values)),
            values,
            markevery=[0, 5, 10, 25, 50, 100],
            marker=marker,
            label=label,
            color=color,
        )
    right.axhline(
        0.992, ls="--", color="#57616a", lw=1, label="Trial criterion (99.2%)"
    )
    right.set(
        xlim=(-0.025, 1.02),
        ylim=(0.70, 1.015),
        xlabel="Weight on each external log likelihood",
        ylabel="Probability odds ratio < 1.55",
    )
    right.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
    right.legend(loc="lower right", fontsize=8, frameon=False)
    for ax in (left, right):
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(length=0, pad=5)
        ax.grid(axis="x", alpha=0.15)
    fig.text(
        0.03,
        0.035,
        "Risk differences use 95% Newcombe intervals. The borrowing analysis uses RENOVATE arm counts and assumes a common treatment effect.",
        fontsize=9,
        color="#384951",
    )
    fig.savefig(ROOT / "support.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()

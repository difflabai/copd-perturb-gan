"""Evaluate screening stability and agreement with available measured perturbations."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path("results/expanded")


def main():
    table = pd.read_csv(ROOT / "screen_ranks.csv", index_col="drug")
    repeats = pd.read_csv(ROOT / "repeat_decisions.csv", index_col="drug")
    checks = []
    for line in ("A549", "HCC515"):
        for cohort in ("primary", "GSE171541"):
            x = table[[cohort, f"measured_{line}_{cohort}"]].dropna()
            checks.append(
                (line, cohort, len(x), spearmanr(x.iloc[:, 0], x.iloc[:, 1]).statistic)
            )
    for other in ("gan", "empirical", "fev1_sensitivity"):
        checks.append(
            (
                other,
                "worst_human",
                len(table),
                spearmanr(table.worst_human, table[other]).statistic,
            )
        )
    for col in (
        "worst_human",
        "primary",
        "GSE171541",
        "gan",
        "empirical",
        "fev1_sensitivity",
    ):
        checks.append(
            (
                "repeat_selected",
                col,
                len(repeats),
                spearmanr(repeats["screen_" + col], repeats["repeat_" + col]).statistic,
            )
        )
    pd.DataFrame(checks, columns=["comparator", "readout", "drugs", "spearman"]).to_csv(
        ROOT / "calibration.csv", index=False
    )

    shown = repeats[repeats.selection == "top"].sort_values(
        ["screen_stratum", "screen_rank"]
    )
    fig, ax = plt.subplots(figsize=(8.1, 4.9), layout="constrained")
    y = np.arange(len(shown))
    ax.axvline(0, color="0.55", lw=1, ls="--")
    for i, (first, second) in enumerate(
        zip(shown.screen_worst_human, shown.repeat_worst_human, strict=True)
    ):
        ax.plot([first, second], [i, i], color="0.72", zorder=1)
    ax.scatter(
        shown.screen_worst_human, y, color="#325991", label="Initial screen", zorder=2
    )
    ax.scatter(
        shown.repeat_worst_human,
        y,
        marker="D",
        color="#b45522",
        label="Fresh model sample",
        zorder=2,
    )
    ax.set_yticks(
        y,
        [
            f"{drug}  ({'peptide' if row.screen_stratum == 'peptide' else row.screen_stratum})"
            for drug, row in shown.iterrows()
        ],
    )
    ax.invert_yaxis()
    ax.set_xlabel("Lower of the two human cohort RNA reversal scores")
    ax.set_title(
        "The three leading drugs in each group, before and after repeat inference"
    )
    ax.legend(loc="best", frameon=False, fontsize=9)
    ax.spines[["right", "top"]].set_visible(False)
    fig.savefig(ROOT / "replication.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()

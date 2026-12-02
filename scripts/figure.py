"""Plot how the choice of measured disease contrast affects the fixed drug screen."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def main():
    ranking = pd.read_csv("results/drug_ranking.csv").sort_values("primary")
    detail = pd.read_csv("results/drug_scores.csv")
    fig, ax = plt.subplots(figsize=(9.4, 5.1), layout="constrained")
    names = ranking.drug.tolist()
    for i, name in enumerate(names):
        d = detail[detail.drug == name]
        ax.scatter(
            d.primary,
            i + np.linspace(-0.12, 0.12, len(d)),
            s=14,
            color="#799eba",
            alpha=0.8,
            linewidths=0,
        )
    datasets = [
        ("primary", "Former smokers with and without COPD", "#00548b", "o"),
        ("atlas", "Emphysema Cell Atlas", "#c14f26", "D"),
        ("adams", "GSE136831, mixed smoking histories", "#986b16", "^"),
    ]
    for key, label, color, marker in datasets:
        ax.scatter(
            ranking[key],
            np.arange(len(names)),
            label=label,
            color=color,
            marker=marker,
            s=50,
            zorder=3,
        )
    ax.axvline(0, color="#444", lw=1)
    ax.grid(axis="x", color="#d9dfe3", lw=0.6, zorder=0)
    ax.set_axisbelow(True)
    ax.set_yticks(range(len(names)), [n.capitalize() for n in names])
    ax.set_xlabel("Cosine with the direction toward the comparison group")
    ax.set_title(
        "All eight drug scores change sign across AT2 cohorts",
        loc="left",
        weight="bold",
    )
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.legend(
        frameon=False,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.17),
        ncol=2,
        fontsize=9,
    )
    fig.savefig("results/drug_scores.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()

"""Summarize the nested training curves and held-donor comparisons."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

OUT = Path("results/duration")


def main():
    selection = json.loads((OUT / "selection.json").read_text())
    inner = pd.concat(pd.read_csv(p) for p in sorted(OUT.glob("inner*-seed*.csv")))
    curves = (
        inner.groupby(["fold", "steps", "group", "seed"])
        .energy.mean()
        .groupby(["fold", "steps"])
        .mean()
        .rename("energy")
        .reset_index()
    )
    curves["selected"] = [
        selection["selected"][str(row.fold)] == row.steps for row in curves.itertuples()
    ]
    curves.to_csv(OUT / "learning_curves.csv", index=False)
    fig, ax = plt.subplots(figsize=(7.7, 4.3), layout="constrained")
    for (fold, group), color in zip(
        curves.groupby("fold"), ["#075D87", "#ad5828", "#607521"], strict=True
    ):
        ax.plot(
            group.steps,
            group.energy,
            color=color,
            lw=1.8,
            marker=".",
            label=f"Fold {fold + 1}",
        )
        pick = group[group.selected]
        ax.scatter(
            pick.steps,
            pick.energy,
            marker="o",
            facecolor="white",
            edgecolor=color,
            s=75,
            linewidths=2,
            zorder=3,
        )
    ax.set_xscale("log")
    ticks = [100, 300, 1000, 2000, 4000, 12000, 20000]
    if curves.steps.max() > ticks[-1]:
        ticks.append(int(curves.steps.max()))
    ax.set_xticks(ticks, [f"{t:,}" for t in ticks])
    ax.minorticks_off()
    ax.set_ylabel("Validation energy distance (lower is better)")
    ax.set_xlabel("Training updates (log scale)")
    ax.set_title(
        "Open circles show the duration chosen on validation donors",
        loc="left",
        weight="bold",
        fontsize=12,
    )
    ax.spines[["right", "top"]].set_visible(False)
    ax.grid(axis="y", color="#d9dfe3", lw=0.6)
    ax.legend(frameon=False, ncols=3)
    fig.savefig(OUT / "learning_curves.png", dpi=160)
    plt.close(fig)

    internal = pd.read_csv(OUT / "outer_scores.csv")
    baseline = pd.read_csv(OUT / "all_cells_baseline.csv")
    external = pd.read_csv(OUT / "external_at2_scores.csv")
    rows = []

    def add(dataset, model, scores, column="energy"):
        keys = ["fold", "group"]
        if "seed" in scores:
            keys.append("seed")
        means = scores.groupby(keys)[column].mean().groupby("fold").mean()
        for fold, value in means.items():
            rows.append((dataset, model, str(fold), value))
        rows.append((dataset, model, "all", means.mean()))

    for checkpoint, subset in [
        ("300 updates", internal.steps.eq(300)),
        ("selected", internal.selected),
        ("terminal", internal.terminal),
    ]:
        for condition in ["matched", "swapped"]:
            add(
                "Primary",
                f"{checkpoint}, {condition}",
                internal[subset & internal.condition.eq(condition)],
            )
    add("Primary", "empirical", baseline)
    add("External atlas", "selected, matched", external, "particle_gan")
    add("External atlas", "empirical", external, "empirical")
    summary = pd.DataFrame(rows, columns=["cohort", "model", "fold", "mean_energy"])
    summary.to_csv(OUT / "heldout_summary.csv", index=False)
    print(summary[summary.fold == "all"].to_string(index=False))


if __name__ == "__main__":
    main()

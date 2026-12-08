"""Show the measured sweat/symptom pairs and the independent trial comparison."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from source import HERE

COL = {"ivacaftor": "#a04224", "placebo": "#205b74"}


def figure():
    df = pd.read_csv(HERE / "paired_panel.csv")
    other = pd.read_csv(HERE / "swap/paired_panel.csv").set_index("record")
    nct = pd.read_csv(HERE / "registered.csv").query("endpoint=='bcss_change'")
    marginal = pd.read_csv(HERE / "symptom_panel.csv")
    fig, (a, b) = plt.subplots(
        1, 2, figsize=(10.8, 4.7), gridspec_kw={"width_ratios": [1.35, 1]}
    )
    for arm, g in df.groupby("arm"):
        a.scatter(
            g.sweat_change,
            g.bcss_change,
            s=65,
            marker="s" if arm == "ivacaftor" else "o",
            color=COL[arm],
            edgecolor="white",
            lw=0.7,
            label=arm.capitalize(),
            zorder=3,
        )
    changed = df[df.arm.to_numpy() != other.loc[df.record, "arm"].to_numpy()]
    a.scatter(
        changed.sweat_change,
        changed.bcss_change,
        s=175,
        marker="o",
        facecolors="none",
        edgecolors="#292925",
        lw=1.3,
        label="Disputed arm label",
        zorder=4,
    )
    a.axvline(-10, ls="--", lw=1.1, color="#666e73")
    a.axhline(-1, ls=":", lw=1.1, color="#666e73")
    a.set_xlim(-32, 4)
    a.set_ylim(-7, 9)
    a.set_xlabel("Change in sweat chloride (mmol/L)")
    a.set_ylabel("Change in BCSS symptom score")
    a.set_title(
        "Day 14 in the nine paired records", fontweight="bold", loc="left", fontsize=11
    )
    a.legend(loc="upper left", frameon=False, fontsize=8)
    for j, arm in enumerate(["ivacaftor", "placebo"]):
        m = marginal[marginal.arm == arm].bcss_change.mean()
        v = nct[nct.arm == arm].iloc[0]
        x = np.array([0, 1]) + (j - 0.5) * 0.25
        b.bar(x, [m, v["mean"]], width=0.22, color=COL[arm], label=arm.capitalize())
        for xi, val, n in zip(
            x, [m, v["mean"]], [len(marginal[marginal.arm == arm]), int(v.n)]
        ):
            b.text(
                xi,
                val + (0.13 if val >= 0 else -0.12),
                f"{val:+.1f}\nn={n}",
                ha="center",
                va="bottom" if val >= 0 else "top",
                fontsize=8,
            )
    b.axhline(0, color="#666e73", lw=1.0)
    b.set_ylim(-3.5, 3.3)
    b.set_xticks([0, 1], ["Pilot, day 14", "Independent trial, week 12"])
    b.set_ylabel("Mean BCSS change (lower is better)")
    b.set_title(
        "Symptom change in two COPD trials", fontweight="bold", loc="left", fontsize=11
    )
    for ax in [a, b]:
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=0.15)
        ax.set_axisbelow(True)
    fig.subplots_adjust(left=0.08, right=0.98, top=0.88, bottom=0.17, wspace=0.36)
    fig.savefig(HERE / "sweat_and_symptoms.png", dpi=175, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    figure()

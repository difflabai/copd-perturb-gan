"""Original plot of approximate ELF3 measurements and sensitivity to baseline imbalance."""

from io import BytesIO

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from brush import HERE, endpoints, value

INK = "#162C38"
SLATE = "#47616B"
TEAL = "#006C61"
WARM = "#BA4D24"
BG = "#FAFBF9"
GRID = "#D9E2E2"


def chart():
    row = pd.read_csv(HERE / "axes.csv").query('gene=="ELF3"').iloc[0]
    obs = value(row, endpoints()["6C"])
    info = pd.read_csv(HERE / "stability.csv").set_index("gene").loc["ELF3"]
    main = pd.read_csv(HERE / "changes.csv").set_index("gene").loc["ELF3"]
    assert info.q_up == 7 and info.p_up == 1 and np.isclose(main.holm, 39 / 330)
    mpl.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "text.color": INK,
            "xtick.color": SLATE,
            "ytick.color": SLATE,
            "font.size": 11,
            "axes.facecolor": BG,
            "figure.facecolor": BG,
        }
    )
    fig = plt.figure(figsize=(12, 6.6))

    def text(x, y, s, color=INK, size=11, weight="normal"):
        fig.text(
            x, y, s, ha="left", va="center", fontsize=size, color=color, weight=weight
        )

    text(
        0.048,
        0.94,
        "COPD   /   BRONCHIAL BRUSHINGS                                           NCT03989271    •    6 MONTHS",
        TEAL,
        11,
        "bold",
    )
    text(
        0.047,
        0.864,
        "ELF3 rose in seven of seven quercetin recipients",
        size=24,
        weight="bold",
    )
    text(
        0.048,
        0.801,
        "One of four placebo recipients also showed an increase. The quercetin group started lower.",
        SLATE,
        13,
    )
    for i, (name, values, col) in enumerate(
        [("Placebo   ·   4", obs[:4], SLATE), ("Quercetin   ·   7", obs[4:], TEAL)]
    ):
        left = 0.093 + i * 0.221
        ax = fig.add_axes([left, 0.292, 0.175, 0.403])
        ax.set_yscale("log")
        ax.set_xlim(-0.15, 1.15)
        ax.set_ylim(0.0028, 5)
        ax.set_xticks([0, 1], ["Before", "Month 6"])
        ticks = [0.005, 0.01, 0.05, 0.1, 0.5, 1, 5]
        ax.set_yticks(ticks, [f"{x:g}" if not i else "" for x in ticks])
        ax.minorticks_off()
        ax.tick_params(length=0, pad=6)
        ax.spines[:].set_visible(False)
        ax.grid(axis="y", lw=0.75, color=GRID)
        ax.set_axisbelow(True)
        for a, b in values:
            color = col if b > a else WARM
            ax.plot(
                [0, 1],
                [a, b],
                color=color,
                alpha=0.85,
                lw=1.55,
                marker="o",
                ms=6,
                mec=BG,
                mew=0.7,
            )
        ax.set_title(name, fontweight="bold", pad=12, color=col, fontsize=13)
    text(0.072, 0.205, "ELF3 relative to GAPDH, logarithmic scale", SLATE, 11)
    text(0.555, 0.713, "Estimated difference between arms", INK, 13, "bold")
    text(0.555, 0.666, "Quercetin minus placebo, in expression units", SLATE, 11)
    ax = fig.add_axes([0.566, 0.349, 0.371, 0.26])
    ax.set_xlim(-0.16, 2.4)
    ax.set_xticks([0, 0.5, 1, 1.5, 2])
    ax.set_ylim(-0.4, 1.86)
    ax.set_yticks([])
    ax.tick_params(length=0, pad=6)
    ax.spines[:].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=0.75)
    ax.axvline(0, color=SLATE, lw=1.1)
    for j, (name, tag) in enumerate(
        [
            ("Change from baseline", "change"),
            ("Adjusted for baseline", "baseline_adjusted"),
        ]
    ):
        y = 1.11 - 1.07 * j
        v = info[tag]
        ax.text(0.04, y + 0.31, name, fontsize=11, weight="bold")
        ax.hlines(
            y, info[tag + "_omit_min"], info[tag + "_omit_max"], color=TEAL, lw=2.5
        )
        ax.plot(v, y, marker="o", color=TEAL, ms=10, mec=BG)
        ax.text(
            2.45, y, f"+{v:.2f}", ha="right", va="center", weight="bold", color=TEAL
        )
    text(0.555, 0.234, "Dots use all 11 pairs. Lines show estimates after", SLATE, 10.5)
    text(0.555, 0.203, "omitting each person in turn.", SLATE, 10.5)
    text(
        0.048,
        0.133,
        "The change comparison gave P ≈ 0.009 before correction and 0.118 across 13 markers.",
        INK,
        12,
        "bold",
    )
    text(
        0.048,
        0.081,
        "Exploratory reconstruction from Figure 6C, doi.org/10.1186/s12931-024-02742-0. Three participants lacked paired brushings.",
        SLATE,
        10,
    )
    text(
        0.048,
        0.047,
        "Marker changes alone cannot establish improvement in breathing or lung function.",
        SLATE,
        10,
    )
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=150)
    plt.close(fig)
    return buf.getvalue()


if __name__ == "__main__":
    (HERE / "elf3.png").write_bytes(chart())

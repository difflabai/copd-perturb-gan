"""Original visualization of approximate readings and their allocation bound."""

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ink, grey, green, blue, amber, rule = (
    "#102940",
    "#42576a",
    "#007465",
    "#265D96",
    "#b6451b",
    "#d5dfe6",
)
mpl.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "text.color": ink,
        "axes.labelcolor": grey,
        "xtick.color": grey,
        "ytick.color": grey,
        "font.size": 11,
        "axes.spines.top": False,
        "axes.spines.left": False,
        "axes.spines.right": False,
        "axes.edgecolor": rule,
        "xtick.bottom": False,
        "ytick.left": False,
    }
)


def build():
    dots = pd.read_csv(HERE / "dots.csv")
    dose = pd.read_csv(HERE / "dose.csv", dtype={"group_or_nominal_uM": str})
    stats = pd.read_csv(HERE / "barrier.csv").iloc[0]
    assert stats.worst_count == 5 and stats.best_count == 6
    fig = plt.figure(figsize=(12.6, 7.25))

    def note(x, y, s, sz=11, color=ink, bold=False):
        fig.text(
            x,
            y,
            s,
            fontsize=sz,
            color=color,
            fontweight="bold" if bold else "normal",
            va="top",
        )

    note(
        0.055,
        0.95,
        "SMOKING-RELATED COPD     /     HUMAN AIRWAY CULTURES",
        10,
        green,
        True,
    )
    note(
        0.055,
        0.89,
        "Quercetin improved a measure of airway barrier function",
        23,
        ink,
        True,
    )
    note(
        0.055,
        0.814,
        "At 1 µM, at least five of six culture pairs improved under every possible pairing of the plotted points.",
        13,
    )
    note(0.055, 0.715, "Six donors per group", 15, ink, True)
    note(
        0.055,
        0.667,
        "Day 8 resistance in Ω·cm²   •   horizontal lines mark medians",
        10,
        grey,
    )
    note(0.556, 0.715, "Dose comparison in one COPD donor", 15, ink, True)
    note(
        0.556, 0.667, "Resistance in Ω·cm²   •   averages over three repeats", 10, grey
    )
    a = fig.add_axes([0.099, 0.307, 0.368, 0.31])
    b = fig.add_axes([0.595, 0.307, 0.333, 0.31])
    for ax in (a, b):
        ax.set_axisbelow(True)
        ax.grid(axis="y", color=rule, lw=0.8)
        ax.tick_params(axis="x", pad=6)
    a.set_ylim(230, 930)
    a.set_yticks([300, 450, 600, 750])
    a.set_xlim(-0.52, 2.51)
    for i, (key, col) in enumerate(
        zip(["vehicle", "quercetin", "normal"], [grey, green, blue], strict=True)
    ):
        y = dots[dots.group.eq(key)].ohm_cm2.values
        k = np.median(y)
        a.plot([i - 0.27, i + 0.27], [k, k], lw=2.5, color=col)
        a.scatter(
            i + np.array([-0.1, 0.095, -0.19, 0.0, 0.19, 0.02]),
            y,
            s=68,
            lw=1.75,
            facecolors="white",
            edgecolors=col,
            zorder=3,
        )
        a.text(
            i,
            895,
            f"{k:.0f}",
            ha="center",
            va="center",
            weight="bold",
            color=col,
            fontsize=12,
        )
    a.set_xticks([0, 1, 2], ["COPD\nvehicle", "COPD\n1 µM", "Healthy\nreference"])
    for label, name, col, m, dy in [
        ("1", "1 µM", green, "o", 0),
        ("0.1", "0.1 µM", blue, "s", -38),
        ("vehicle", "Vehicle", grey, "^", 39),
    ]:
        d = dose[dose.measure.eq("TER") & dose.group_or_nominal_uM.eq(label)]
        b.plot(d.day, d.estimate, lw=2, marker=m, ms=6, color=col)
        b.text(
            10.42,
            d.estimate.values[-1] + dy,
            name,
            color=col,
            weight="bold",
            va="center",
            fontsize=10.5,
        )
    b.set_ylim(0, 653)
    b.set_yticks([0, 200, 400, 600])
    b.set_xticks([4, 6, 8, 10], ["Day 4", "6", "8", "10"])
    b.set_xlim(3.72, 12.66)
    note(
        0.055,
        0.175,
        "The median closed about 73% of the gap to the healthy",
        11,
        green,
        True,
    )
    note(0.055, 0.143, "reference. The donor pairings are unknown.", 11)
    note(
        0.556,
        0.175,
        "At 5 µM the authors reported extensive cell loss.",
        11,
        amber,
        True,
    )
    note(0.556, 0.143, "Resistance was unavailable at that concentration.", 11)
    note(
        0.055,
        0.068,
        "Estimates from McCluskey et al., Respiratory Research (2024), Fig. 1 and Supplementary Fig. 1, CC BY 4.0.   doi.org/10.1186/s12931-024-02742-0",
        9,
        grey,
    )
    fig.savefig(HERE / "barrier.png", dpi=171, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    build()

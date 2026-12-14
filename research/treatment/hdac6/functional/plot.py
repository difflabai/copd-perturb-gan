"""Show the measured group summaries and the fixed cell-line translation on separate axes."""

import argparse
import io

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from points import HERE

INK = "#102A3F"
SUB = "#43596B"
TEAL = "#006B69"
AMBER = "#B24014"
LINE = "#D7DFE4"
BG = "#F2F6F7"


def chart():
    m = pd.read_csv(HERE / "measurements.csv")
    s = pd.read_csv(HERE / "shape.csv")
    d = m[m.figure == "6B"].sort_values("acy_um")
    fig = plt.figure(figsize=(10.8, 6.4), dpi=145, facecolor="white")

    def label(x, y, s, size, c=INK, bold=False, **kw):
        fig.text(
            x,
            y,
            s,
            fontsize=size,
            color=c,
            fontweight="bold" if bold else "normal",
            va="center",
            **kw,
        )

    label(
        0.041,
        0.951,
        "COPD    /    PRIMARY AIRWAY CULTURES    /    ACY-1083",
        9,
        TEAL,
        True,
    )
    label(
        0.041,
        0.896,
        "A model based on tubulin overstates the gain in transport",
        19,
        INK,
        True,
    )
    label(
        0.041,
        0.838,
        "Three donors with COPD. Speeds are relative to each donor’s unchallenged airway cells.",
        11,
        SUB,
    )
    label(0.041, 0.751, "Bead speed under TNF challenge", 13, INK, True)
    label(0.041, 0.706, "Mean and range across three donor measurements", 9, SUB)
    label(0.557, 0.751, "Share of the gain at 10 µM", 13, INK, True)
    label(0.557, 0.706, "Change from vehicle at two lower concentrations", 9, SUB)
    a = fig.add_axes([0.095, 0.285, 0.346, 0.356])
    b = fig.add_axes([0.607, 0.285, 0.339, 0.356])
    for ax in [a, b]:
        ax.set_ylim(0, 110)
        ax.set_yticks([0, 25, 50, 75, 100], labels=["0", "25%", "50%", "75%", "100%"])
        ax.grid(axis="y", color=LINE, lw=0.8)
        ax.set_axisbelow(True)
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.tick_params(axis="both", length=0, labelcolor=SUB, labelsize=9.5, pad=5)
    a.set_xlim(-0.48, 3.6)
    a.set_xticks(np.arange(4), labels=["Vehicle", "0.1 µM", "1 µM", "10 µM"])
    for i, r in enumerate(d.itertuples()):
        c = SUB if i == 0 else TEAL
        a.plot([i, i], [r.min, r.max], lw=2.5, color=c, zorder=2)
        a.scatter([i, i], [r.min, r.max], s=45, marker="_", linewidths=2, color=c)
        a.scatter([i], [r.mean], s=86, edgecolor="white", lw=1.2, color=c, zorder=4)
        a.text(
            i,
            r.max + 4,
            f"{r.mean:.1f}%",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
            color=c,
        )
    b.set_xlim(-0.48, 1.48)
    b.set_xticks([0, 1], labels=["0.1 µM", "1 µM"])
    for j, (key, c) in enumerate([("fraction", TEAL), ("unit_hill", AMBER)]):
        y = 100 * s[key].to_numpy()
        xp = np.arange(2) + (j - 0.5) * 0.33
        b.bar(xp, y, width=0.29, color=c, zorder=2)
        for px, py in zip(xp, y, strict=True):
            b.text(
                px,
                py + 2.4,
                f"{py:.1f}%",
                ha="center",
                va="bottom",
                fontsize=10,
                color=c,
                fontweight="bold",
            )
    label(0.041, 0.20, "100% is the unchallenged vehicle reference.", 9, SUB)
    label(0.564, 0.20, "Observed", 9.5, TEAL, True)
    label(0.686, 0.20, "From tubulin EC50, unit slope", 9.5, AMBER, True)
    fig.add_artist(
        plt.Rectangle(
            (0.038, 0.054),
            0.922,
            0.102,
            transform=fig.transFigure,
            color=BG,
            linewidth=0,
        )
    )
    label(
        0.052,
        0.125,
        "The 79.43 nM tubulin EC50 comes from a different cell system. Nominal levels may differ from free exposure.",
        9.5,
        INK,
    )
    label(
        0.052,
        0.084,
        "Measured speeds come from plotted points. The comparison uses a fixed model. Patient benefit is unknown.",
        9.5,
        INK,
    )
    label(
        0.041,
        0.023,
        "Derived from PLOS ONE 10.1371/journal.pone.0266310, Fig. 6B, and J. Med. Chem. 10.1021/acs.jmedchem.3c01269.",
        8,
        SUB,
    )
    buf = io.BytesIO()
    fig.savefig(buf, format="png", metadata={"Software": "Matplotlib"})
    plt.close(fig)
    return buf.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    opt = parser.parse_args()
    path = HERE / "transport.png"
    data = chart()
    if opt.write:
        path.write_bytes(data)
    else:
        assert path.read_bytes() == data

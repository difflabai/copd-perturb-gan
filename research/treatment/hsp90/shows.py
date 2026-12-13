"""Create the quantitative evidence summary for the airway decision."""

import argparse
import io
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).parent
INK = "#142f46"
MUTED = "#435f70"
TEAL = "#00786d"
RED = "#b84223"
PALE = "#dae5e8"
BLUE = "#335685"


def axis(fig, x, y, title, sub, unit):
    fig.text(x - 0.075, y + 0.266, title, color=INK, weight="bold", fontsize=14)
    fig.text(x - 0.075, y + 0.236, sub, color=MUTED, fontsize=10.5)
    a = fig.add_axes([x, y, 0.342, 0.202])
    a.set_axisbelow(True)
    a.grid(axis="x", color=PALE, linewidth=0.9)
    a.tick_params(length=0, pad=6, labelsize=10, colors=MUTED)
    a.set_xlabel(unit, fontsize=10.5, labelpad=7, color=MUTED)
    for side in a.spines.values():
        side.set_visible(False)
    return a


def draw():
    fig = plt.figure(figsize=(14, 9.4), facecolor="white")
    fig.text(
        0.04,
        0.948,
        "Would BIIB021 preserve mucus clearance?",
        color=INK,
        fontsize=23,
        weight="bold",
    )
    fig.text(
        0.04,
        0.902,
        "Two low concentrations matched an airway RNA response. A much higher concentration blunted the ciliary response in human nasal cells.",
        fontsize=12,
        color=MUTED,
    )
    fig.add_artist(
        plt.Line2D(
            [0.04, 0.963], [0.873, 0.873], transform=fig.transFigure, lw=1.5, color=PALE
        )
    )
    a = axis(
        fig,
        0.115,
        0.548,
        "1   RNA agreement with a different HSP90 drug",
        "Eight airway donors exposed to geldanamycin during IL-13",
        "Cosine with the BIIB021 response in A549 cells",
    )
    s = pd.read_csv(HERE / "stress.csv")
    s = s[
        (s.state == "drug during IL13")
        & (s.features == "drop ten")
        & (s.name == "biib021")
        & (s.dose < 0.13)
    ].sort_values("dose")
    a.axvline(0, color=MUTED, lw=1)
    a.set(xlim=(-0.035, 0.22), ylim=(-0.47, 1.49), xticks=[0, 0.05, 0.10, 0.15, 0.20])
    a.set_yticks([1, 0], ["0.041 µM", "0.123 µM"])
    for i, r in enumerate(s.itertuples()):
        y = 1 - i
        vals = [getattr(r, f"pair_{j}") for j in range(1, 9)]
        a.scatter(
            vals,
            y + np.linspace(-0.11, 0.11, 8),
            s=47,
            edgecolor="white",
            linewidth=0.7,
            color=TEAL,
            alpha=0.85,
            zorder=2,
        )
        a.plot(r.mean, y, marker="D", color=INK, mec="white", ms=9, zorder=3)
        a.text(
            0.216,
            y + 0.18,
            f"{r.positive}/8 positive",
            ha="right",
            color=INK,
            fontsize=10,
        )
    b = axis(
        fig,
        0.60,
        0.548,
        "2   Growth near the two concentrations",
        "PRISM secondary screen in cancer cells, A549 shown separately",
        "Relative growth signal (% of control)",
    )
    g = pd.read_csv(HERE / "curve_growth.csv")
    g = g[
        (g.key == "CHEMBL467399")
        & (g.screen == "PRISM secondary")
        & g.anchor.between(0.035, 0.7)
    ].sort_values("anchor")
    b.axvline(80, lw=1.4, color=RED, ls="--")
    b.text(79.2, 2.43, "80% screen", ha="right", va="center", fontsize=9, color=RED)
    b.set(xlim=(40, 125), ylim=(-0.55, 2.75), xticks=[40, 60, 80, 100, 120])
    b.set_yticks([2, 1, 0], ["0.039 µM", "0.156 µM", "0.625 µM"])
    for i, r in enumerate(g.itertuples()):
        y = 2 - i
        b.plot([100 * r.panel, 100 * r.A549], [y, y], color=PALE, lw=3)
        for value, color, marker, label in [
            (r.A549, TEAL, "o", "A549"),
            (r.panel, BLUE, "s", "Panel median"),
        ]:
            b.plot(
                100 * value,
                y,
                marker=marker,
                ms=8,
                color=color,
                label=label if i == 0 else None,
            )
    b.legend(
        loc="upper right",
        frameon=False,
        fontsize=9,
        ncol=2,
        columnspacing=0.6,
        handletextpad=0.25,
        labelcolor=INK,
    )
    c = axis(
        fig,
        0.115,
        0.17,
        "3   Goblet and cilia markers both fell",
        "Geldanamycin plus IL-13 versus IL-13 alone at 48 hours",
        "Mean change in log₂(1 + TPM) with 95% donor intervals",
    )
    f = pd.read_csv(HERE / "markers.csv")
    m = (
        f[(f.state == "drug during IL13") & (f.offset == 1)]
        .set_index("feature")
        .loc[["goblet", "cilia", "epithelium", "heat shock"]]
    )
    c.set(xlim=(-0.65, 1.27), ylim=(-0.53, 3.53), xticks=[-0.5, 0, 0.5, 1])
    c.set_yticks([3, 2, 1, 0], ["Goblet", "Cilia", "Epithelium", "Heat shock"])
    c.axvline(0, color=MUTED, lw=1.1)
    for j, r in enumerate(m.itertuples()):
        y = 3 - j
        col = RED if j == 1 else BLUE
        c.plot([r.low, r.high], [y, y], color=col, lw=2.25)
        c.plot(r.mean, y, "o", ms=8, color=col)
        c.text(
            max(0.085, r.high + 0.05),
            y,
            f"{r.mean:+.2f}",
            color=col,
            fontsize=9.5,
            va="center",
        )
    e = axis(
        fig,
        0.60,
        0.17,
        "4   High exposure blunted stimulated beating",
        "Peak response to apigenin, five experiments from four people",
        "Peak ciliary beat frequency above baseline (%)",
    )
    data = pd.read_csv(HERE / "cilia.csv")
    means = 100 * (data[data.threshold == 90].iloc[[0, 3, 2, 4]].normalized - 1)
    e.set(xlim=(0, 20), ylim=(-0.53, 3.53), xticks=[0, 5, 10, 15, 20])
    e.set_yticks(
        [3, 2, 1, 0], ["Stimulus alone", "+ BIIB021", "+ Geldanamycin", "+ VER 155008"]
    )
    for j, v in enumerate(means):
        col = [BLUE, RED, MUTED, MUTED][j]
        e.barh(3 - j, v, 0.47, color=col)
        e.text(v + 0.38, 3 - j, f"{v:.1f}%", va="center", color=col, fontsize=10)
    fig.add_artist(
        plt.Line2D(
            [0.04, 0.963],
            [0.096, 0.096],
            transform=fig.transFigure,
            lw=1.15,
            color=PALE,
        )
    )
    fig.text(
        0.04,
        0.063,
        "Panel 1 shows donors as dots and means as diamonds after excluding ten stress genes. Both concentrations refer to BIIB021 in A549 cells.",
        fontsize=10.5,
        color=MUTED,
    )
    fig.text(
        0.04,
        0.035,
        "Panel 4 shows approximate means from Cells (2022), Fig. 6B. BIIB021 was tested at 10 µM. The effect at 0.041 or 0.123 µM is unknown.",
        fontsize=10.5,
        color=MUTED,
    )
    raw = io.BytesIO()
    fig.savefig(raw, dpi=140, format="png")
    plt.close(fig)
    return raw.getvalue()


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--write", action="store_true")
    p = HERE / "airway.png"
    b = draw()
    if cli.parse_args().write:
        p.write_bytes(b)
    if p.read_bytes() != b:
        raise ValueError("Image mismatch")

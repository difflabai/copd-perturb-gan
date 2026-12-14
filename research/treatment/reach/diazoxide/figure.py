"""Draw the complete series and observed human target coverage. No endpoint fitting."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent
ink = "#163140"
blue = "#006a83"
orange = "#a84918"
red = "#9e3659"
green = "#087d6b"


def make():
    t = pd.read_csv(ROOT / "record.csv")
    params = pd.read_csv(ROOT / "plasma.csv")
    x = pd.read_csv(ROOT / "evidence.csv")
    x = x[x.group.eq("COPD") & x.type.eq("Ciliated") & x.minimum.eq(20)]
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 11,
            "text.color": ink,
            "axes.labelcolor": ink,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "axes.edgecolor": "#c8d2d6",
            "xtick.color": ink,
            "ytick.color": ink,
            "xtick.major.size": 0,
            "ytick.major.size": 0,
        }
    )
    fig = plt.figure(figsize=(12, 7.15), facecolor="white")

    def label(x, y, title, sz=11, bold=False, col=ink, **kwargs):
        fig.text(
            x,
            y,
            title,
            weight="bold" if bold else "normal",
            color=col,
            size=sz,
            **kwargs,
        )

    label(0.04, 0.935, "Diazoxide in lung cells", 22, True)
    label(
        0.04,
        0.884,
        "The two selected RNA scores come from one series. Human airway samples give sparse target evidence.",
        12,
    )
    ax = fig.add_axes([0.092, 0.265, 0.47, 0.46])
    label(0.04, 0.788, "A    A549 RNA at 24 hours", 14, True)
    ax.set_xscale("log")
    ax.set_xlim(0.006, 17)
    ax.set_ylim(-0.084, 0.106)
    ax.set_xticks(
        [0.01, 0.03, 0.1, 0.3, 1, 3, 10],
        labels=["0.01", "0.03", "0.1", "0.3", "1", "3", "10"],
    )
    ax.set_yticks([-0.06, -0.03, 0, 0.03, 0.06, 0.09])
    ax.set_xlabel("Nominal concentration (µM, log scale)", labelpad=10)
    ax.set_ylabel("Opposition to the COPD RNA contrast", labelpad=8)
    ax.grid(axis="y", color="#e6edef", linewidth=0.8)
    ax.minorticks_off()
    ax.axhline(0, color="#b5c7cb", linewidth=1)
    cut = t.threshold.unique().item()
    ax.axhline(cut, color=ink, linestyle=(0, (4, 3)), lw=1.1)
    ax.text(0.008, 0.057, "Cutoff", size=9, va="bottom")
    for name, color, marker in zip(
        ["REP.A023", "REP.B023", "CPC011"],
        [blue, orange, red],
        ["o", "s", "^"],
        strict=True,
    ):
        a = t[t.project.eq(name)].sort_values("pert_dose")
        ax.scatter(
            a.pert_dose,
            a.rna,
            c=color,
            label=name,
            marker=marker,
            s=68,
            edgecolors="white",
            zorder=4,
        )
    pair = (
        params.loc[params.reference.eq("Compiled"), ["high", "low"]]
        .to_numpy()
        .flatten()
    )
    b = t[t.pert_dose.isin(pair)]
    assert len(b) == 2
    ax.scatter(
        b.pert_dose, b.rna, facecolors="none", edgecolors=blue, lw=1.4, s=190, zorder=5
    )
    ax.legend(
        loc="lower left",
        bbox_to_anchor=(-0.04, 0.002),
        ncol=1,
        frameon=False,
        fontsize=9,
        handletextpad=0.4,
    )
    label(0.61, 0.788, "B    Human ciliated cells in COPD", 14, True)
    label(0.61, 0.733, "People with both RNAs in their pooled cells", 10)
    label(0.61, 0.688, "ABCC9 with", 10, True)
    label(0.814, 0.688, "KCNJ11", 10, True, blue, ha="center")
    label(0.927, 0.688, "KCNJ8", 10, True, green, ha="center")
    for i, (s, title) in enumerate(
        [
            ("GSE136831", "GSE136831"),
            ("GSE171541", "GSE171541"),
            ("Rustam", "Distal airways"),
        ]
    ):
        y = 0.63 - i * 0.088
        f = x[x.study.eq(s) & x.pair.str.startswith("ABCC9_")].set_index("pair")
        assert len(f) == 2 and f.same_cells.sum() == 0
        label(0.61, y, title, 11, True)
        label(0.61, y - 0.029, f"{f.cells.iloc[0]:,} cells", 9, False, "#526976")
        for j, k in enumerate(["ABCC9_KCNJ11", "ABCC9_KCNJ8"]):
            r = f.loc[k]
            label(
                [0.814, 0.927][j],
                y - 0.011,
                f"{r.aggregates} / {r.people}",
                13,
                True,
                [blue, green][j],
                ha="center",
            )
    label(0.61, 0.352, "No pairs in the same cell at this cutoff", 11, True)
    label(0.61, 0.315, "At ≥20 cells per person, detection was too sparse", 10)
    label(0.61, 0.286, "to conclude that the channel was absent.", 10)
    label(
        0.04,
        0.108,
        "Rings mark levels selected using the compiled free plasma peak. Each point represents one RNA signature.",
        10,
    )
    label(
        0.04,
        0.068,
        "The RNA score measures gene expression. Neither panel measures mucus transport, breathing or flare-ups.",
        10,
    )
    fig.savefig(ROOT / "diazoxide.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    make()

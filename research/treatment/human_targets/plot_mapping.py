"""Plot the exclusion check for two versioned snapshots."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
ink = "#112E3D"
accent = "#B04424"
base = "#085F5A"
muted = "#405E6B"
paper = "#FAFAF6"


def render(d):
    fig = plt.figure(figsize=(12.0, 7.2), facecolor=paper, dpi=165)

    def put(x, y, text, n=12, c=ink, b=False, ha="left"):
        return fig.text(
            x,
            y,
            text,
            color=c,
            fontsize=n,
            fontweight="bold" if b else "normal",
            ha=ha,
            va="center",
        )

    def rect(x, y, w, h, c):
        fig.add_artist(
            Rectangle((x, y), w, h, color=c, lw=0, transform=fig.transFigure)
        )

    put(0.06, 0.935, "DIFFLAB    /    COPD    +    HUMAN GENETICS", 11, base, True)
    put(0.94, 0.935, "OPEN TARGETS   •   12 DEC 2026", 10, muted, True, "right")
    put(0.06, 0.85, "How a heart rhythm study entered a COPD shortlist", 23, ink, True)
    put(
        0.06,
        0.781,
        "We removed one FinnGen study and counted which targets lost all qualifying COPD evidence.",
        13,
    )
    rect(0.06, 0.704, 0.018, 0.023, base)
    put(0.087, 0.715, "Retain support from other studies", 11, base, True)
    rect(0.53, 0.704, 0.018, 0.023, accent)
    put(0.557, 0.715, "Only supported by the arrhythmia study", 11, accent, True)
    put(0.06, 0.637, "RELEASE", 10, muted, True)
    put(
        0.189,
        0.637,
        "TARGETS WITH AN EXACT COPD LABEL   /   GWAS EVIDENCE SCORE ≥ 0.5",
        10,
        muted,
        True,
    )
    put(0.94, 0.637, "REMOVED", 10, muted, True, "right")
    q = d[d.cutoff == 0.5]
    assert len(q) == 2
    for i, r in enumerate(q.itertuples()):
        y = 0.548 - 0.132 * i
        put(0.06, y, r.version, 16, ink, True)
        a = 0.555 * r.after_exclusion / q.targets.max()
        b = 0.555 * r.only_this_source / q.targets.max()
        rect(0.187, y - 0.04, a, 0.08, base)
        rect(0.187 + a, y - 0.04, b, 0.08, accent)
        put(0.187 + a / 2, y, f"{r.after_exclusion}", 15, "white", True, "center")
        if b > 0.045:
            put(
                0.187 + a + b / 2,
                y,
                f"{r.only_this_source}",
                15,
                "white",
                True,
                "center",
            )
        put(
            0.94,
            y,
            f"{r.only_this_source} / {r.targets}  ({r.only_this_source / r.targets:.0%})",
            13,
            accent,
            True,
            "right",
        )
    rect(0.06, 0.242, 0.88, 0.084, "#E4F0EE")
    put(0.08, 0.284, "KCND3", 13, base, True)
    put(
        0.195,
        0.284,
        "This link led to vernakalant. The original endpoint measured cardiac arrhythmias.",
        12,
        ink,
    )
    put(
        0.06,
        0.181,
        "Count distinct Ensembl targets in direct GWAS credible-set evidence. The score cutoff is our choice.",
        11,
        muted,
    )
    put(
        0.06,
        0.131,
        "Removing a mapping changes the evidence available here. It cannot exclude a biological role in COPD.",
        11,
        muted,
    )
    put(
        0.06,
        0.061,
        "Source   Open Targets 26.09 and 26.12    /    FINNGEN_R12_CARDIAC_ARRHYTM    /    MONDO_0005002",
        10,
        muted,
        True,
    )
    fig.savefig(HERE / "mapping.png", facecolor=paper)
    plt.close(fig)


if __name__ == "__main__":
    render(pd.read_csv(HERE / "mapping_impact.csv", dtype={"version": str}))

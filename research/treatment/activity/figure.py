"""Render the randomized comparison from aggregates only."""

import argparse
from io import BytesIO

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image

from trials import HERE


def figure():
    f = (
        pd.read_csv(HERE / "responses.csv")
        .query("trial=='acbt' and endpoint=='walk25_cat2'")
        .set_index("missing")
    )
    g = pd.read_csv(HERE / "sensitivity.csv")
    rows = [
        ("Reported pairs", f.loc["available"]),
        ("Missing outcomes against add-on", f.loc["worst"]),
        ("Baseline FEV₁/FVC below 70%", g.query("group=='ratio_under70'").iloc[0]),
        (
            "CAT drop of at least 3 points",
            g.query("group=='all' and cat_reduction==3").iloc[0],
        ),
    ]
    return render(
        rows,
        "Who walked farther and reported fewer symptoms?",
        "Gain at least 25 m in six minutes and lower the COPD Assessment Test (CAT) score by at least 2 points.",
        "The average added gain was 19.5 m and the average extra CAT reduction was 1.0 point.",
        (-5, 85),
        [0, 20, 40, 60, 80],
    )


def breath():
    d = pd.read_csv(HERE / "concurrent.csv")
    sub = d[(d["sample"] == "complete") & (d.missing == "available")].set_index(
        "endpoint"
    )
    rows = [
        (label, sub.loc["walk30+cat2" + suffix])
        for label, suffix in [
            ("Walking and CAT", ""),
            ("Both and Dyspnoea-12 down ≥3", "+d12_3"),
            ("Both and Dyspnoea-12 down ≥6", "+d12_6"),
            ("Both and mMRC down ≥1 grade", "+mmrc"),
        ]
    ]
    return render(
        rows,
        "How many also felt less breathless?",
        "Walk at least 30 m farther in six minutes and lower the COPD Assessment Test (CAT) score by at least 2.",
        "Only one person met both targets and improved by six points on Dyspnoea-12.",
        (-16, 78),
        [0, 20, 40, 60],
    )


def render(rows, title, target, lesson, limits, ticks):
    ink = "#142E39"
    grey = "#39596A"
    green = "#007267"
    orange = "#904119"
    bg = "#FCFCF9"
    fig = plt.figure(figsize=(12.6, 7.1), facecolor=bg)

    def text(x, y, s, size=12, c=ink, b=False, align="left"):
        fig.text(
            x,
            y,
            s,
            ha=align,
            va="center",
            fontsize=size,
            fontweight="bold" if b else "normal",
            color=c,
        )

    text(
        0.042,
        0.941,
        "COPD    /    THREE MONTHS    /    RANDOMIZED EXERCISE STUDY",
        11,
        green,
        True,
    )
    text(0.042, 0.861, title, 23, ink, True)
    text(
        0.042,
        0.779,
        "Both groups did whole-body breathing exercises. The add-on group was assigned 30 extra minutes per day.",
        13,
        grey,
    )
    text(0.042, 0.694, "Joint target", 12, green, True)
    text(
        0.153,
        0.694,
        target,
        12,
        ink,
    )
    top = 0.61
    step = 0.085
    for x, s, align in [
        (0.042, "Analysis", "left"),
        (0.364, "Add-on", "center"),
        (0.449, "Control", "center"),
        (0.627, "Difference in percentage points", "center"),
        (0.862, "Estimate [95% CI]", "center"),
    ]:
        text(x, top, s, 11, grey, True, align)
    ax = fig.add_axes([0.507, top - 4.5 * step, 0.245, 4 * step], facecolor=bg)
    ax.set(xlim=limits, ylim=(-0.5, 3.5), xticks=ticks, yticks=[])
    ax.axvline(0, color=grey, lw=1, ls="--")
    ax.spines[:].set_visible(False)
    ax.tick_params(axis="x", labelsize=10, length=0, pad=3, colors=grey)
    for i, (desc, r) in enumerate(rows):
        y = top - step * (i + 1)
        c = [green, green, grey, grey][i]
        text(0.042, y, desc, 12, ink, i == 0)
        for arm, x in [("extra", 0.364), ("control", 0.449)]:
            text(
                x,
                y,
                f"{int(r[arm + '_success'])}/{int(r[arm + '_n'])}",
                13,
                c,
                True,
                "center",
            )
        ax.plot(
            100 * np.array([r.lo, r.hi]),
            [3 - i, 3 - i],
            lw=2.5,
            solid_capstyle="round",
            color=c,
        )
        ax.scatter(
            100 * r.difference, 3 - i, s=80, color=c, edgecolor="white", zorder=3
        )
        text(
            0.862,
            y,
            f"+{r.difference * 100:.1f}  [{r.lo * 100:.1f}, {r.hi * 100:.1f}]",
            12,
            c,
            True,
            "center",
        )
    text(
        0.042,
        0.169,
        lesson,
        13,
        ink,
        True,
    )
    text(
        0.042,
        0.115,
        "These data cannot separate the breathing technique from the extra time. Smoking history and harms need verification.",
        11,
        orange,
    )
    text(
        0.042,
        0.052,
        "DiffLab   /   Secondary analysis of PLOS ONE 10.1371/journal.pone.0349597.s001   /   Exploratory comparisons   /   Newcombe score intervals",
        9,
        grey,
    )
    buf = BytesIO()
    fig.savefig(buf, dpi=165, format="png")
    plt.close(fig)
    return buf.getvalue()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    for path, payload in [("walk.png", figure()), ("breath.png", breath())]:
        file = HERE / path
        if args.write:
            file.write_bytes(payload)
        else:
            np.testing.assert_array_equal(
                np.asarray(Image.open(file)), np.asarray(Image.open(BytesIO(payload)))
            )

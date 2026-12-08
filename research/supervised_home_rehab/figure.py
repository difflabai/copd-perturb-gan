"""Display held activity-time outcomes alongside the named iTrain comparison."""

import argparse
from io import BytesIO
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from trial import HERE, baseline, measured


def figure(cache, write):
    d = baseline(cache)
    held = measured(cache, d[d.held], ["POST_ADL"])
    names = pd.read_csv(HERE / "itrain.csv")
    fig, (a, b) = plt.subplots(
        1,
        2,
        figsize=(9.3, 3.8),
        layout="constrained",
        gridspec_kw={"width_ratios": [1, 1.25]},
    )
    teal, orange = "#176880", "#ab5431"
    for arm, color in [(1, teal), (2, orange)]:
        g = held[held.GROUP == arm]
        gains = np.sort((g.PRE_ADL - g.POST_ADL).to_numpy())
        # Offset equal and nearby observations horizontally, never along the gain axis.
        x = arm + np.resize([-0.08, 0.07, -0.02, 0.13, -0.13], len(gains))
        a.scatter(
            x, gains, color=color, alpha=0.85, s=31, edgecolors="white", linewidths=0.5
        )
        a.hlines(gains.mean(), arm - 0.22, arm + 0.22, color="black", lw=2)
    a.axhline(0, ls="--", lw=1, color="#777777")
    a.set(
        xticks=[1, 2],
        xticklabels=["Group 1", "Group 2"],
        xlim=(0.55, 2.45),
        ylabel="Time saved on daily tasks (recorded units)",
    )
    a.set_title("Six weeks · 15 held patients per group", loc="left", fontsize=11)
    y = np.arange(3)
    start = np.zeros(3)
    for count, label, c in [
        (names.favorable_global_change, "Favorable", teal),
        (
            names.rated_global_change_6mo - names.favorable_global_change,
            "Other rating",
            "#8498a5",
        ),
        (names.randomized - names.rated_global_change_6mo, "Unmeasured", "#dbdfdf"),
    ]:
        b.barh(y, count, left=start, color=c, label=label)
        for yi, (left, v) in enumerate(zip(start, count, strict=True)):
            b.text(
                left + v / 2,
                yi,
                str(v),
                ha="center",
                va="center",
                color="white" if c != "#dbdfdf" else "#252525",
                fontsize=9,
            )
        start += count
    b.set(
        yticks=y,
        yticklabels=["Supervised", "Independent", "Usual care"],
        xlabel="People randomized to each program",
        xlim=(0, 40),
    )
    b.invert_yaxis()
    b.set_title("Six months · iTrain patient-rated change", loc="left", fontsize=11)
    b.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.20),
        ncol=3,
        frameon=False,
        fontsize=8,
    )
    for ax in [a, b]:
        ax.spines[["right", "top"]].set_visible(False)
    buffer = BytesIO()
    fig.savefig(buffer, format="png", dpi=155)
    plt.close(fig)
    path = HERE / "home_rehabilitation.png"
    if write:
        path.write_bytes(buffer.getvalue())
    elif buffer.getvalue() != path.read_bytes():
        raise AssertionError(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    figure(args.cache, args.write)

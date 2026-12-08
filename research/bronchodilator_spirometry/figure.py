"""Plot the held-wave ratio changes and the volumes behind the threshold crossings."""

import argparse
from io import BytesIO

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from spirometry import HERE


def figure(write):
    p = pd.read_csv(HERE / "paired_observations.csv").merge(
        pd.read_csv(HERE / "maneuver_checks.csv")[["SEQN", "group"]],
        on="SEQN",
        validate="one_to_one",
    )
    colors = {
        "remained_below": "#8498a4",
        "crossed_without_requiring_smaller_fvc": "#166657",
        "crossed_requires_smaller_fvc": "#af5227",
    }
    labels = {
        "remained_below": "Remained below (66)",
        "crossed_without_requiring_smaller_fvc": "Crossed without needing lower FVC (33)",
        "crossed_requires_smaller_fvc": "Crossed only with lower FVC (12)",
    }
    fig, (a, b) = plt.subplots(1, 2, figsize=(11.0, 5.3))
    a.plot([0.20, 0.70], [0.20, 0.70], ls=":", color=".55", lw=1, zorder=0)
    a.axhline(0.70, color=".45", lw=1, ls="--", zorder=0)
    b.axhline(0, color=".65", lw=1, ls=":", zorder=0)
    b.axvline(0, color=".65", lw=1, ls=":", zorder=0)
    for k, c in colors.items():
        g = p[p.group.eq(k)]
        a.scatter(
            g.ratio,
            g.post_ratio,
            s=20,
            color=c,
            alpha=0.85,
            label=labels[k],
            edgecolors="none",
        )
        if k != "remained_below":
            b.scatter(
                g.fvc_change, g.fev1_change, s=26, color=c, alpha=0.9, edgecolors="none"
            )
    a.set(
        xlabel="FEV₁/FVC before albuterol",
        ylabel="FEV₁/FVC after albuterol",
        title="All 111 paired tests",
    )
    b.set(
        xlabel="Change in FVC (mL)",
        ylabel="Change in FEV₁ (mL)",
        title="45 ratios that reached 0.70",
    )
    for ax in (a, b):
        ax.spines[["top", "right"]].set_visible(False)
    handles, leg = a.get_legend_handles_labels()
    fig.legend(
        handles,
        leg,
        loc="lower center",
        ncol=3,
        frameon=False,
        fontsize=9,
        bbox_to_anchor=(0.50, 0.055),
    )
    fig.suptitle(
        "A higher ratio can reflect a smaller forced vital capacity",
        fontsize=16,
        y=0.95,
    )
    fig.subplots_adjust(left=0.085, right=0.97, top=0.80, bottom=0.25, wspace=0.34)
    out = BytesIO()
    fig.savefig(out, format="png", dpi=145)
    plt.close(fig)
    path = HERE / "paired_volumes.png"
    if write:
        path.write_bytes(out.getvalue())
    elif path.read_bytes() != out.getvalue():
        raise ValueError("Figure differs")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    figure(p.parse_args().write)

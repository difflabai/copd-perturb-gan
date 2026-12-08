"""Render clinical changes across people and randomized regimen differences."""

import argparse
from io import BytesIO

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from feno_data import HERE


def figure(write):
    d = pd.read_csv(HERE / "paired_outcomes.csv")
    r = pd.read_csv(HERE / "randomized_effects.csv")
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11, 4.35), layout="constrained")
    ax.axvline(0.1, color="#7d8586", lw=1, ls="--")
    ax.axhline(2, color="#7d8586", lw=1, ls="--")
    for flag, label, marker, color in [
        (False, "Reference within 10%", "o", "#296c75"),
        (True, "Reference changed >10%", "x", "#a14432"),
    ]:
        rows = d[d.reference_flag == flag]
        ax.scatter(
            rows.litre_gain,
            rows.cat_gain,
            label=label,
            marker=marker,
            s=55,
            color=color,
        )
    ax.set_title("Twenty people after budesonide", loc="left", fontweight="bold")
    ax.set_xlabel("Change in post-bronchodilator FEV₁ (L)")
    ax.set_ylabel("CAT improvement (points)")
    ax.legend(loc="lower right", frameon=True, fontsize=8)
    bx.axvline(0, color="#70797a", ls="--", lw=1)
    for ypos, (source, group, label) in enumerate(
        [
            ("Su", "low", "Su · lower FeNO"),
            ("Su", "high", "Su · higher FeNO"),
            ("Wu", "low", "Wu · lower FeNO"),
            ("Wu", "high", "Wu · higher FeNO"),
        ]
    ):
        f = r[
            (r.study == source)
            & (r.outcome == "CAT")
            & (r.subgroup == group)
            & r.visit.isin(["week12", "endpoint"])
        ].iloc[0]
        bx.errorbar(
            f.benefit,
            ypos,
            xerr=np.array([[f.benefit - f.lower_approx], [f.upper_approx - f.benefit]]),
            fmt="o",
            color="#305d84" if group == "high" else "#687477",
            capsize=4,
            ms=7,
        )
        bx.text(-4.6, ypos + 0.20, label, fontsize=9)
    bx.set_xlim(-5, 8.5)
    bx.set_ylim(-0.6, 3.6)
    bx.set_yticks([])
    bx.set_title("Steroid combination versus LAMA", loc="left", fontweight="bold")
    bx.set_xlabel("Additional CAT improvement (points, approximate 95% CI)")
    for a in (ax, bx):
        a.spines[["right", "top"]].set_visible(False)
    b = BytesIO()
    fig.savefig(b, dpi=160, format="png", facecolor="white")
    plt.close(fig)
    path = HERE / "steroid_response.png"
    if write:
        path.write_bytes(b.getvalue())
    elif path.read_bytes() != b.getvalue():
        raise ValueError("Plot changed")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    figure(p.parse_args().write)

"""Display documented early and late quits alongside treatment-related function."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent


def draw():
    r = json.loads((ROOT / "results.json").read_text())
    measured = json.loads((ROOT / "observations.json").read_text())["fev1_ml"]
    fig, (a, b) = plt.subplots(
        1, 2, figsize=(10.4, 4.2), gridspec_kw={"width_ratios": [1.15, 1]}
    )
    rows = r["observed_by_early_status"]
    x = np.array([100 * row["later_quit"] / row["n"] for row in rows])
    lo, hi = 100 * np.array([row["wilson_95"] for row in rows]).T
    y = np.arange(2)
    a.errorbar(
        x,
        y - 0.15,
        xerr=[x - lo, hi - x],
        fmt="o",
        capsize=3,
        color="#14656b",
        label="Observed (95% CI)",
    )
    for offset, method, color, marker, label in [
        (0, "raw", "#af531e", "D", "LHS rates"),
        (0.15, "primary", "#65508f", "x", "ParticleGAN"),
    ]:
        a.scatter(
            100 * np.array(r["methods"][method]["conditional"]),
            y + offset,
            marker=marker,
            c=color,
            label=label,
        )
    a.set_yticks(y, ["Verified quit\nat month 6", "No verified quit\nat month 6"])
    a.set_ylim(1.45, -0.55)
    a.set_xlim(0, 100)
    a.set_xlabel("Verified quit at month 12 (%)")
    a.set_title("Independent nicotine-replacement trial", fontsize=11)
    a.legend(
        loc="upper center",
        bbox_to_anchor=(0.48, -0.19),
        ncol=2,
        fontsize=8,
        frameon=False,
    )
    keys = ["scanlon_year1", "tashkin_week12", "tashkin_week24", "tashkin_week52"]
    y = np.arange(len(keys))
    for offset, group, color, marker, label in [
        (-0.11, "quit", "#14656b", "o", "Quitters"),
        (0.11, "smoking", "#804c33", "s", "Continuing smokers"),
    ]:
        b.scatter(
            [measured[k][group] for k in keys],
            y + offset,
            c=color,
            marker=marker,
            label=label,
        )
    b.axvline(0, color="#888", lw=0.9)
    b.set_yticks(
        y, ["LHS year 1", "Tashkin week 12", "Tashkin week 24", "Tashkin week 52"]
    )
    b.set_ylim(3.5, -0.6)
    b.set_xlabel("Change in FEV₁ from baseline (mL)")
    b.set_title("Lung function by observed smoking status", fontsize=11)
    b.legend(
        loc="upper center",
        bbox_to_anchor=(0.49, -0.19),
        ncol=2,
        fontsize=8,
        frameon=False,
    )
    for ax in (a, b):
        ax.grid(axis="x", alpha=0.18)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
    fig.subplots_adjust(left=0.14, right=0.98, top=0.89, bottom=0.25, wspace=0.57)
    fig.savefig(ROOT / "cessation.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    draw()

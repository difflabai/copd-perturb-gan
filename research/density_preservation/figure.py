"""Plot the two human experiments on their original measurement scales."""

import json

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from cultures import PANELS
from profiles import ROOT


def plot():
    fig, (culture, density) = plt.subplots(1, 2, figsize=(10.6, 4.0))
    fig.subplots_adjust(left=0.08, right=0.975, top=0.83, bottom=0.20, wspace=0.77)
    teal, gray = "#116b64", "#536579"
    for i, panel in enumerate(PANELS.values()):
        bottom, top, limit = panel["axis"]
        for j, key in enumerate(("control", "treated")):
            y = (bottom - np.array(panel[key])[:, 1]) * limit / (bottom - top)
            x = i + (j - 0.5) * 0.34
            color = (gray, teal)[j]
            culture.scatter(
                x + np.linspace(-0.055, 0.055, len(y)),
                y,
                s=27,
                color=color,
                label=("Vehicle", "Osteoglycin")[j] if i == 0 else None,
                zorder=3,
            )
            culture.hlines(y.mean(), x - 0.11, x + 0.11, color=color, linewidth=2)
    culture.set(
        xlim=(-0.5, 1.5),
        ylim=(0, 3.15),
        xticks=[0, 1],
        xticklabels=["Full-length experiment", "Fragment experiment"],
        ylabel="Colony-forming efficiency (%)",
    )
    culture.legend(loc="upper right", frameon=False, fontsize=9)
    culture.set_title("Colony formation in COPD cultures", loc="left", pad=12)
    rows = json.loads((ROOT / "trials.json").read_text())["RAPID"]["density"]
    for y, key in enumerate(("FRC", "TLC", "TLC + FRC combined")):
        row = rows[key]
        point = row["difference"]
        lo, hi = row["ci"]
        density.errorbar(
            point,
            y,
            xerr=[[point - lo], [hi - point]],
            fmt="o",
            color=teal,
            capsize=4,
            lw=1.8,
        )
    density.axvline(0, ls="--", lw=1, color=gray)
    density.set(
        yticks=[0, 1, 2],
        yticklabels=["Resting expiration", "Full inspiration", "Combined volumes"],
        ylim=(-0.65, 2.65),
        xlim=(-0.42, 1.56),
        xlabel="Difference in annual density change (g/L/year)",
    )
    density.set_title("Augmentation versus placebo in RAPID", loc="left", pad=12)
    for axis in (culture, density):
        axis.spines[["right", "top"]].set_visible(False)
        axis.tick_params(labelsize=9)
    fig.savefig(ROOT / "outcomes.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    plot()

"""Compare selection support with observed yields. Each row refers to a fixed search."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# isort: off
from membership import TASKS, directory

HERE = Path(__file__).resolve().parent
ink = "#142e41"
cyan = "#006f74"
blue = "#2c5c9f"
rust = "#b2561b"
gray = "#546974"
light = "#dde6ea"
methods = ["ParticleGAN", "ParticleGAN controller settings", "Gaussian"]
names = ["ALZ settings", "Game settings", "Gaussian"]
colors = [blue, cyan, rust]


def graph():
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 11,
            "text.color": ink,
            "axes.labelcolor": ink,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "axes.spines.bottom": False,
            "xtick.color": gray,
            "ytick.color": ink,
            "xtick.major.size": 0,
            "ytick.major.size": 0,
        }
    )
    f = plt.figure(figsize=(12, 7), facecolor="white")

    def note(x, y, text, size=11, b=False, col=ink, **kw):
        f.text(
            x, y, text, fontsize=size, weight="bold" if b else "normal", color=col, **kw
        )

    note(0.045, 0.93, "A wider search gave mixed results on the next assay", 20, True)
    note(
        0.045,
        0.874,
        "Each search proposed 24 sets of preferences. We chose on two studies and tested five compounds in a third.",
        11,
    )
    note(0.045, 0.797, "Held study", 11, True)
    note(0.205, 0.797, "Sampler", 11, True)
    note(0.395, 0.797, "Choices in training", 11, True)
    note(0.683, 0.797, "Hits in the held study", 11, True)
    note(0.91, 0.797, "Flags", 11, True)
    for i, (d, txt) in enumerate(
        zip(TASKS, ["Airway growth", "Bone markers", "Neurons + glia"], strict=True)
    ):
        base = directory(d)
        z = pd.read_csv(base / "dispersion.csv")
        results = pd.read_csv(base / "yield.csv").set_index("method")
        early = results.loc["Initial measurement"]
        bot = 0.586 - 0.206 * i
        note(0.045, bot + 0.105, txt, 12, True)
        note(0.045, bot + 0.066, f"Initial only   {early.hits}/5", 10, False, gray)
        note(
            0.045,
            bot + 0.031,
            f"{early.warning} flags" if early.warning != 1 else "1 flag",
            10,
            False,
            gray,
        )
        a = f.add_axes([0.396, bot, 0.226, 0.167])
        b = f.add_axes([0.687, bot, 0.179, 0.167])
        for ax, maxv in [(a, 24), (b, 5)]:
            ax.set_ylim(2.5, -0.5)
            ax.set_xlim(0, maxv)
            ax.set_xticks([])
            ax.set_yticks([])
        for j, (k, col) in enumerate(zip(methods, colors, strict=True)):
            r = z[
                (z["mode"] == "full")
                & (z.stage == "selection")
                & (z.seed == 22)
                & (z.method == k)
            ].iloc[0]
            y = bot + 0.167 * (2.5 - j) / 3
            note(0.205, y, names[j], 11, False, col, va="center")
            if not r.draws:
                assert k not in results.index
                a.text(0, j, "Training failed", va="center", color=gray, size=10)
                b.text(0, j, "No list", va="center", color=gray, size=10)
                note(0.929, y, "–", 11, False, gray, va="center", ha="center")
                continue
            row = results.loc[k]
            x = np.arange(24) + 0.5
            a.scatter(
                x,
                np.full(24, j),
                c=np.where(x < r.unique_sets, col, light),
                s=27,
                marker="s",
                lw=0,
            )
            a.text(
                24.7, j, str(int(r.unique_sets)), color=col, va="center", weight="bold"
            )
            x = np.arange(5) + 0.5
            b.scatter(
                x, np.full(5, j), c=np.where(x < row.hits, col, light), s=100, lw=0
            )
            b.text(5.05, j, str(int(row.hits)), color=col, va="center", weight="bold")
            note(
                0.929,
                y,
                str(int(row.warning)),
                11,
                False,
                ink,
                ha="center",
                va="center",
            )
    note(
        0.045,
        0.103,
        "Squares count distinct three-compound selections across the two source panels, paired by proposal. Circles count screen hits.",
        10,
    )
    note(
        0.045,
        0.059,
        "Population 22. Flags mark assay warnings. Patient harms were not tested. The three outcomes measure different things.",
        10,
    )
    f.savefig(HERE / "feedback.png", dpi=145)
    plt.close(f)


if __name__ == "__main__":
    graph()

"""Display the timing of benefit and the prespecified three-year functional endpoint."""

import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent


def figure():
    rows = list(csv.DictReader((ROOT / "mortality_steps.csv").open()))
    scores = json.loads((ROOT / "scores.json").read_text())
    ts = np.arange(0, 7.001, 0.002)
    fig, axs = plt.subplots(
        1, 2, figsize=(11.5, 4.2), gridspec_kw={"width_ratios": [1.18, 1]}
    )
    left, right = axs
    for key, label, color in [
        ("A2", "Lower exercise", "#167351"),
        ("B2", "Higher exercise", "#72518b"),
    ]:
        curves = []
        for arm in ["medical", "surgery"]:
            r = [
                (float(i["year"]), float(i["cumulative_mortality"]))
                for i in rows
                if i["panel"] == key and i["arm"] == arm
            ]
            t, p = np.asarray(r).T
            curves.append(p[np.maximum(0, np.searchsorted(t, ts, side="right") - 1)])
        diff = curves[0] - curves[1]
        area = 12 * np.r_[0, np.cumsum(diff[:-1] * np.diff(ts))]
        left.plot(ts, area, color=color, lw=2.8, label=label)
    left.axhline(0, color="#6a7278", linewidth=0.9, ls="--")
    left.scatter(5.367, 0, color="#72518b", s=28, zorder=3)
    left.annotate(
        "5.4 years",
        xy=(5.367, 0),
        xytext=(4.7, 3.2),
        arrowprops={"arrowstyle": "-", "color": "#72518b"},
        color="#57396d",
        fontsize=9,
    )
    left.set_title(
        "Time alive with low upper-zone perfusion",
        loc="left",
        fontweight="bold",
        fontsize=12,
    )
    left.set_xlabel("Years since randomization")
    left.set_ylabel("Additional months alive per person")
    left.legend(frameon=False, loc="upper left")
    for y, rate, interval in zip(
        [1, 0], scores["target_gain"], scores["target_gain_ci"], strict=True
    ):
        lo, hi = np.array(interval) * 100
        right.plot([lo, hi], [y, y], color="#245f85", lw=2)
        right.scatter(100 * rate, y, color="#245f85", s=53, zorder=3)
        right.text(100 * rate, y + 0.14, f"{100 * rate:+.1f}", ha="center", fontsize=10)
    right.axvline(0, color="#6a7278", linewidth=0.9, ls="--")
    right.set_yticks([1, 0], ["Low perfusion", "Higher perfusion"])
    right.set_ylim(-0.48, 1.48)
    right.set_xlim(-4, 41)
    right.set_xlabel("Additional quality-of-life responders per 100")
    right.set_title(
        "Higher-exercise patients at three years",
        loc="left",
        fontweight="bold",
        fontsize=12,
    )
    for ax in axs:
        ax.spines[["top", "right"]].set_visible(False)
    fig.text(
        0.02,
        0.02,
        "Surgery compared with medical care in NETT. Response required an 8-point SGRQ improvement. Bars show 95% intervals.",
        fontsize=9,
        color="#36454f",
    )
    fig.tight_layout(rect=(0, 0.08, 1, 1), w_pad=2)
    fig.savefig(ROOT / "perfusion.png", dpi=155)
    plt.close(fig)


if __name__ == "__main__":
    figure()

"""Render the hospital time course and its independent arterial comparison."""

import matplotlib.pyplot as plt
import numpy as np
from source import ROOT, load


def figure():
    data = load("observations.json")
    fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.5), layout="constrained")
    ax, bx = axes
    points = data["threshold_counts"]
    t = [int(k) for k in points if k.isdigit()]
    for arm, color, marker in [("oxygen", "#a34318", "o"), ("air", "#216271", "s")]:
        frac = [100 * points[str(x)][arm][0] / points[str(x)][arm][1] for x in t]
        ax.plot(t, frac, "-" + marker, color=color, ms=4.5, label=arm.capitalize())
    for a, b in [(0, 15), (20, 35)]:
        ax.axvspan(a, b, color="#d8d9d5", alpha=0.44, zorder=-2)
    ax.set(
        title="During two ward treatments",
        xlabel="Minutes from first nebulisation",
        ylabel="People with a CO₂ rise ≥4 mmHg (%)",
        xticks=range(0, 36, 5),
        ylim=(-2, 36),
    )
    ax.legend(frameon=False, loc="upper left", title="Driving gas")
    out = load("results.json")["cross_study"]["timepoints"]
    minutes = [r["minute"] for r in out]
    obs = np.array([r["adjusted_transcutaneous"] for r in out])
    lo, hi = np.array([r["observed_interval"] for r in out]).T
    bx.plot(
        minutes,
        [r["pooled"] for r in out],
        marker="D",
        color="#75618b",
        label="1984 arterial, both strata",
    )
    bx.errorbar(
        minutes,
        obs,
        yerr=[obs - lo, hi - obs],
        color="#216271",
        marker="o",
        capsize=3,
        label="2018 transcutaneous, 95% CI",
    )
    bx.axvline(15, color="#8a877d", ls=":", lw=1)
    bx.set(
        title="First treatment across two trials",
        xlabel="Minutes from first nebulisation",
        xticks=minutes,
        ylabel="Oxygen minus air, CO₂ change (mmHg)",
        ylim=(0, 8),
    )
    bx.legend(frameon=False, loc="upper left", fontsize=9)
    for axis in axes:
        axis.spines[["top", "right"]].set_visible(False)
        axis.grid(axis="y", color="#d8d8d8", lw=0.65, zorder=-3)
        axis.set_axisbelow(True)
    fig.savefig(ROOT / "timecourse.png", dpi=165)
    plt.close(fig)


if __name__ == "__main__":
    figure()

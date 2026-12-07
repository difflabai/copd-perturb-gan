"""Show questionnaire discordance and the independent subgroup mean forecasts."""

import json
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
d = np.genfromtxt(ROOT / "changes.csv", names=True, delimiter=",")
fig, (ax, bx) = plt.subplots(
    1,
    2,
    figsize=(10.5, 4.3),
    layout="constrained",
    gridspec_kw={"width_ratios": [1.2, 1]},
)
cat, lcq = d["cat_change"], d["lcq_change"]
miss = (cat > -2) & (lcq >= 1.3)
ax.axhline(1.3, color="#617378", linestyle="--", linewidth=1)
ax.axvline(-2, color="#617378", linestyle="--", linewidth=1)
# Source markers with the same coordinates remain distinct in all analyses.
for s, color, label in [
    (~miss, "#427489", "Other plotted pairs"),
    (miss, "#b14b30", "Cough improved, CAT missed"),
]:
    ax.scatter(
        cat[s],
        lcq[s],
        s=28,
        color=color,
        alpha=0.75,
        linewidths=0.3,
        edgecolors="white",
        label=label,
    )
ax.set(
    xlabel="CAT change (lower is better)",
    ylabel="LCQ change (higher is better)",
    title="Three-month change in the UK device trial",
)
ax.legend(frameon=False, fontsize=8, loc="lower left")
external = json.loads((ROOT / "external.json").read_text())
pred = json.loads((ROOT / "group_forecasts.json").read_text())["means"]
pos = np.arange(2)
styles = [
    ("Measured in Portugal", external["observed_lcq_means"], "#162c37", "o"),
    ("UK linear regression", pred["continuous_cat"], "#427489", "s"),
    ("UK challenger ParticleGAN", pred["challenger"], "#b14b30", "^"),
]
for i, (label, v, color, marker) in enumerate(styles):
    bx.scatter(
        pos + 0.1 * (i - 1), v, marker=marker, s=65, color=color, label=label, zorder=3
    )
bx.axhline(0, color="#889597", linewidth=0.8)
bx.set(
    xlim=(-0.45, 1.45),
    ylim=(-1, 3.5),
    xticks=pos,
    xticklabels=[
        "CAT improved ≥2\n35 participants",
        "CAT improved <2\nor worsened\n10 participants",
    ],
    ylabel="Mean LCQ change",
    title="Transfer to pulmonary rehabilitation",
)
bx.legend(frameon=False, fontsize=8, loc="upper right")
for a in (ax, bx):
    a.spines[["top", "right"]].set_visible(False)
fig.savefig(ROOT / "responses.png", dpi=155)

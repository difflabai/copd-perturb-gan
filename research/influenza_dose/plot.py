"""Show published relative effects beside computed absolute risk differences."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parent
effects = json.loads((ROOT / "scores.json").read_text())["one_season"]
# Primary paper Figure 2. The pooled group includes both countries and both strata.
groups = [
    ("All older adults", "Overall", 8.8, 1.7, 15.5),
    ("Denmark", "DANFLU-2", 5.9, -2.1, 13.3),
    ("Galicia, Spain", "GALFLU", 23.7, 6.6, 37.7),
    ("Chronic lung disease", "CLD", 4.3, -10.2, 17.0),
    ("Without chronic lung disease", "no_CLD", 10.7, 2.3, 18.4),
]
fig, ax = plt.subplots(figsize=(9.8, 3.7))
fig.subplots_adjust(left=0.31, right=0.76, top=0.75, bottom=0.20)
ax.axvline(0, color="#697583", lw=1)
for i, (_, key, estimate, lower, upper) in enumerate(groups):
    y = [4.5, 3.2, 2.3, 1, 0.1][i]
    color = "#0f675e" if key in ("Overall", "CLD") else "#3f536a"
    ax.errorbar(
        estimate,
        y,
        xerr=[[estimate - lower], [upper - estimate]],
        fmt="o",
        color=color,
        capsize=3,
        markersize=6,
    )
    ax.text(
        1.2,
        y,
        f"{effects[key]['fewer_per_1000']:.2f}",
        transform=ax.get_yaxis_transform(),
        ha="center",
        va="center",
    )
ax.set_yticks([4.5, 3.2, 2.3, 1, 0.1], [g[0] for g in groups])
ax.set_ylim(-0.5, 5.3)
ax.set_xlim(-16, 42)
ax.set_xticks([-10, 0, 10, 20, 30, 40])
ax.xaxis.set_major_formatter(FuncFormatter(lambda x, pos: f"{x:.0f}%"))
ax.set_xlabel("Relative reduction with high dose (95% CI)")
ax.set_axisbelow(True)
ax.grid(axis="x", alpha=0.15)
ax.spines[["top", "right", "left"]].set_visible(False)
ax.tick_params(axis="y", length=0)
fig.text(
    0.04,
    0.93,
    "First hospital admission for influenza or pneumonia",
    fontsize=16,
    weight="bold",
)
fig.text(
    0.04,
    0.84,
    "High-dose versus standard-dose influenza vaccine in randomized adults aged 65 and older",
)
ax.text(
    1.2, 1.00, "Fewer per 1,000", transform=ax.transAxes, ha="center", weight="bold"
)
fig.text(
    0.04,
    0.035,
    "Source: FLUNITY-HD, Figure 2. Country and lung-disease groups are subsets of the pooled trials.",
    fontsize=9,
)
fig.savefig(ROOT / "admissions.png", dpi=140)

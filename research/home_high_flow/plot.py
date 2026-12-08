"""Draw the two decisions on a common scale, with participant bootstrap intervals."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

folder = Path(__file__).resolve().parent
paired = pd.read_csv(folder / "paired.csv").set_index("comparator")
sensitivity = pd.read_csv(folder / "encoding_sensitivity.csv")
fig, axes = plt.subplots(1, 2, figsize=(11, 4.1), layout="constrained")
panels = [
    (
        axes[0],
        paired.loc[
            ["arm_rate", "logistic", "stratum", "prior_admissions", "prior_days"]
        ],
        [
            "Lottery",
            "Logistic regression",
            "Prior admission (yes/no)",
            "Most prior admissions",
            "Most prior bed-days",
        ],
        "fewer_admitted",
        "ParticleGAN allocation",
        "Fewer people admitted per 100\nwith ParticleGAN than with the listed rule",
    ),
    (
        axes[1],
        sensitivity[sensitivity.endpoint.eq("people_admitted")],
        ["As printed", "If controls include\nprior admissions"],
        "ltot_minus_hf",
        "Trial admission counts",
        "Fewer people admitted per 100\nwith high flow plus oxygen than oxygen alone",
    ),
]
for ax, data, labels, col, title, xlabel in panels:
    point = data[col].to_numpy() * 100
    lo, hi = data.lower.to_numpy() * 100, data.upper.to_numpy() * 100
    pos = np.arange(len(data))
    ax.axvline(0, color="#888888", linewidth=1)
    ax.errorbar(
        point,
        pos,
        xerr=np.stack([point - lo, hi - point]),
        fmt="o",
        color="#15646b",
        capsize=3,
    )
    ax.set_yticks(pos, labels)
    ax.set_ylim(len(data) - 0.45, -0.55)
    ax.set_xlim(-23, 35)
    ax.set_xticks([-20, -10, 0, 10, 20, 30])
    ax.set_title(title, loc="left", fontweight="bold")
    ax.set_xlabel(xlabel)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
fig.savefig(folder / "admissions.png", dpi=150, facecolor="white")
plt.close(fig)

"""Compare the proposed second assay with the measured alternatives."""

import argparse
from io import BytesIO
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent


def build(write):
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11.6, 5.2), layout="constrained")
    current = pd.read_csv(HERE / "donor_decisions.csv")
    current = current[(current.assay == "current") & (current.threshold == 1)]
    primary = (
        current[
            (current.method == "primary")
            & (current.seed == "ensemble")
            & (current.view == "both")
            & (current.updates == 3000)
            & (current.policy == "conditional")
        ]
        .set_index("donor")
        .sort_index()
    )
    x = np.arange(4)
    full = current[current.method == "full_panel"].set_index("donor").loc[primary.index]
    fixed = (
        current[current.method == "fixed_icenticaftor"]
        .set_index("donor")
        .loc[primary.index]
    )
    ax.scatter(
        x - 0.16, full.achieved, label="All three drugs", s=72, c="#143b65", marker="o"
    )
    ax.scatter(
        x,
        fixed.achieved,
        label="Ivacaftor and icenticaftor",
        s=68,
        c="#46836d",
        marker="x",
    )
    ax.scatter(
        x + 0.16,
        primary.achieved,
        label="ParticleGAN decision",
        s=48,
        c="#ba4f12",
        marker="D",
    )
    names = {"stop": "stop", "GLPG1837": "+ GLPG1837", "icenticaftor": "+ icenticaftor"}
    ax.set_xticks(x, [f"{d}\n{names[c]}" for d, c in primary.choice.items()])
    ax.set_xlabel("COPD donor and model’s second-assay decision")
    ax.set_ylabel("Best measured gain available (µA/cm²)")
    ax.set_title("A   Airway current", loc="left", fontweight="bold")
    ax.legend(loc="upper left", frameon=False, fontsize=9)
    ax.set_xlim(-0.5, 3.5)
    df = pd.read_csv(HERE / "prediction_errors.csv")
    df = df[df.assay == "transport"]
    primary = df[
        (df.method == "primary") & (df.seed == "ensemble") & (df.updates == 3000)
    ].sort_values("donor")
    base = df[df.method == "paired_empirical"].sort_values("donor")
    direct = df[
        (df.method == "gain_primary") & (df.seed == "ensemble") & (df.updates == 3000)
    ].sort_values("donor")
    xx = np.arange(5)
    for delta, values, c, m, title in [
        (-0.24, primary.gain, "#143b65", "o", "Measured additional gain"),
        (0, base.predicted_positive_gain, "#46836d", "x", "Other donors’ paired gains"),
        (
            0.13,
            primary.predicted_positive_gain,
            "#ba4f12",
            "D",
            "ParticleGAN, fitted velocities",
        ),
        (
            0.26,
            direct.predicted_positive_gain,
            "#79529c",
            "+",
            "ParticleGAN, fitted gains",
        ),
    ]:
        bx.scatter(xx + delta, values, c=c, s=60, marker=m, label=title)
    bx.axhline(1, ls="--", lw=1, c="#777")
    bx.set_xticks(xx, primary.donor)
    bx.set_xlabel("Smoke-exposed donor cultures, ordered by ivacaftor response")
    bx.set_ylabel("Additional bead velocity with SK-POT1 (µm/s)")
    bx.set_title("B   Mucus movement", loc="left", fontweight="bold")
    bx.legend(loc="upper left", frameon=False, fontsize=9)
    bx.set_ylim(
        -0.12,
        max(3.6, 1.42 * max(primary.gain.max(), primary.predicted_positive_gain.max())),
    )
    for p in [ax, bx]:
        p.spines[["right", "top"]].set_visible(False)
        p.grid(axis="y", alpha=0.2)
    buf = BytesIO()
    fig.savefig(buf, dpi=160, format="png")
    plt.close(fig)
    dest = HERE / "second_assay.png"
    if write:
        dest.write_bytes(buf.getvalue())
    elif dest.read_bytes() != buf.getvalue():
        raise ValueError("Figure differs")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    build(p.parse_args().write)

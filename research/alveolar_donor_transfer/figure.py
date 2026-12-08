"""Plot paired airway RNA outcomes from independent randomized patient groups."""

import argparse
import io
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent


def figure():
    fig, (left, right) = plt.subplots(1, 2, figsize=(12.5, 4.7), layout="constrained")
    trial = pd.read_csv(ROOT / "airway_effects.csv")
    external = pd.read_csv(ROOT / "glucold_effects.csv")
    panels = [
        (
            left,
            trial,
            "population",
            [
                ("all", "All paired patients"),
                ("Current-smoker", "Current smokers"),
                ("Ex-smoker", "Former smokers"),
            ],
            "DISARM",
            "Budesonide added to formoterol · 12 weeks",
            "RNA-sequencing score difference",
        ),
        (
            right,
            external,
            "comparison",
            [
                ("fluticasone_6m", "Fluticasone · 6 months"),
                ("combination_6m", "Combination · 6 months"),
                ("continuous_fluticasone_30m", "Fluticasone · 30 months"),
                ("combination_30m", "Combination · 30 months"),
                ("continuation_vs_withdrawal", "Continue vs withdraw"),
            ],
            "GLUCOLD",
            "Independent bronchial biopsy comparisons",
            "Microarray score difference",
        ),
    ]
    for ax, frame, key, labels, title, subtitle, xlabel in panels:
        ax.set_title(title + "\n", loc="left", size=15, fontweight="bold")
        ax.text(0, 1.01, subtitle, transform=ax.transAxes, fontsize=10)
        ax.axvline(0, linestyle="--", color="0.55", lw=1)
        for j, (method, color, marker, name) in enumerate(
            [
                ("primary", "#126865", "o", "ParticleGAN"),
                ("empirical", "#9b4e2d", "s", "Measured donor direction"),
            ]
        ):
            sub = (
                frame[frame["endpoint" if key == "population" else "method"] == method]
                .set_index(key)
                .loc[[x[0] for x in labels]]
            )
            x = sub.difference.to_numpy()
            y = np.arange(len(labels)) + (j - 0.5) * 0.24
            ax.errorbar(
                x,
                y,
                xerr=np.array([x - sub.low95, sub.high95 - x]),
                fmt=marker,
                color=color,
                capsize=3,
                markersize=5,
                lw=1.5,
                label=name,
            )
        ax.set_yticks(range(len(labels)), [v for _, v in labels])
        ax.set_ylim(len(labels) - 0.5, -0.5)
        ax.set_xlabel(xlabel)
        ax.spines[["left", "top", "right"]].set_visible(False)
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="x", color="0.93")
        ax.set_axisbelow(True)
    left.legend(loc="upper left", bbox_to_anchor=(0, -0.14), frameon=False)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150)
    plt.close(fig)
    return buf.getvalue()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    dest = ROOT / "airway_trials.png"
    data = figure()
    if p.parse_args().write:
        dest.write_bytes(data)
    else:
        assert dest.read_bytes() == data

"""Visualize the observed room-air walks and the independent treatment crossover."""

import argparse
from io import BytesIO
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from walk_data import HERE, people


def render(cache, write):
    room = people(cache).query("oxygen == 0")
    table = pd.read_csv(HERE / "home_trial_counts.csv")
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.8), layout="constrained")
    ax, trial = axes
    for (end, nadir), count in (
        room.groupby(["second_end", "second_nadir"]).size().items()
    ):
        color = "#ae5024" if end > 88 and nadir <= 88 else "#32677c"
        ax.scatter(
            end,
            nadir,
            s=34 * count,
            color=color,
            alpha=0.95,
            edgecolor="white",
            zorder=3,
        )
        if count > 1:
            ax.text(
                end,
                nadir,
                str(count),
                color="white",
                ha="center",
                va="center",
                fontsize=6,
                zorder=4,
            )
    ax.axhline(88.5, color="#888", linewidth=1, linestyle="--")
    ax.axvline(88.5, color="#888", linewidth=1, linestyle="--")
    ax.set(
        xlabel="End of repeat walk, SpO₂ (%)",
        ylabel="Lowest recorded during repeat walk, SpO₂ (%)",
        title="Room-air repeat walks · 28 people",
    )
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlim(room.second_nadir.min() - 2, 100)
    ax.set_ylim(room.second_nadir.min() - 2, 100)
    ax.text(
        0.97,
        0.06,
        "Five ended above 88% after\nreaching 88% or lower",
        ha="right",
        va="bottom",
        transform=ax.transAxes,
        color="#854019",
        fontsize=9,
        bbox={"facecolor": "white", "alpha": 0.85, "edgecolor": "none", "pad": 2},
    )
    vals = (
        table.groupby("acute_response")
        .agg(n=("people", "sum"))
        .reindex([True, False])
        .n
    )
    r = (
        table[table.later_crq_response]
        .set_index("acute_response")
        .reindex([True, False])
    )
    categories = [
        (r.wanted_oxygen, "Later benefit and wanted oxygen", "#216e69"),
        (r.people - r.wanted_oxygen, "Later benefit and declined oxygen", "#78aba6"),
        (vals - r.people, "No measured later benefit", "#c6ced0"),
    ]
    left = np.zeros(2)
    for counts, label, color in categories:
        trial.barh([1, 0], counts, left=left, label=label, color=color, height=0.5)
        for i, count in enumerate(counts):
            trial.text(
                left[i] + count / 2,
                1 - i,
                str(int(count)),
                ha="center",
                va="center",
                color="white" if color == "#216e69" else "#14282e",
                fontweight="bold",
            )
        left += counts
    trial.set(
        yticks=[1, 0],
        yticklabels=["Acute response", "No acute response"],
        xlabel="People",
        xlim=(0, 30),
        ylim=(-0.8, 1.5),
        title="Oxygen versus air at home · 41 people",
    )
    trial.legend(loc="lower left", bbox_to_anchor=(0, -0.34), frameon=False, fontsize=9)
    for axis in axes:
        axis.spines[["top", "right"]].set_visible(False)
        axis.title.set_fontsize(12)
        axis.tick_params(length=3)
    output = BytesIO()
    fig.savefig(output, format="png", dpi=150, metadata={"Software": "Matplotlib"})
    plt.close(fig)
    path = HERE / "walking_and_home_oxygen.png"
    if write:
        path.write_bytes(output.getvalue())
    elif path.read_bytes() != output.getvalue():
        raise ValueError("Figure reproduction failed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    render(args.cache, args.write)

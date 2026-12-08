"""Plot threshold frequencies and external six-month walking outcomes."""

import argparse

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from source import HERE


def figure(output):
    s = pd.read_csv(HERE / "spread_scores.csv")
    s = s.query(
        "study=='LIBERATE' and arm=='absent' and not adjusted and (seed=='source' or (method=='primary' and seed=='ensemble' and updates==3000))"
    )
    rates = s.pivot(index="method", columns="outcome", values="forecast")
    obs = s.drop_duplicates("outcome").set_index("outcome").observed
    rates.loc["trial"] = obs
    fig, (bars, cdf) = plt.subplots(
        1, 2, figsize=(12.2, 4.9), gridspec_kw={"width_ratios": [1, 1.12]}
    )
    fig.subplots_adjust(left=0.14, right=0.985, top=0.82, bottom=0.23, wspace=0.31)
    colors = ["#e1e7ea", "#6ca9bc", "#215e74"]
    for i, method in enumerate(["trial", "primary", "empirical", "normal"]):
        low, high = rates.loc[method, ["walk_ge25", "walk_ge54"]]
        start = 0
        for idx, (frac, color) in enumerate(
            zip([1 - low, low - high, high], colors, strict=True)
        ):
            bars.barh(i, frac * 100, left=start, color=color, height=0.62)
            if frac > 0:
                bars.text(
                    start + frac * 50,
                    i,
                    f"{100 * frac:.1f}",
                    ha="center",
                    va="center",
                    fontsize=8,
                    color="white" if idx == 2 else "#102d36",
                )
            start += 100 * frac
    bars.set(
        yticks=range(4),
        yticklabels=["LIBERATE trial", "ParticleGAN", "UK sample", "UK normal fit"],
        xlim=(0, 100),
        xlabel="Share of valve recipients (%)",
    )
    bars.invert_yaxis()
    bars.set_title("One-year walking gains", loc="left", fontweight="bold", pad=12)
    bars.legend(
        handles=[
            Patch(color=c, label=l)
            for c, l in zip(colors, ["<25 m", "25 to <54 m", "≥54 m"], strict=True)
        ],
        loc="upper center",
        bbox_to_anchor=(0.5, -0.20),
        frameon=False,
        ncol=3,
        fontsize=9,
        columnspacing=0.85,
    )
    measured = (
        pd.read_csv(HERE / "transform_walk.csv").query("arm=='valve'").walk_m.to_numpy()
    )
    uk = pd.read_csv(HERE / "patients.csv").query("cv=='No'").walk_m.dropna().to_numpy()
    draws = []
    for seed in [22, 251]:
        with np.load(HERE / "weights" / f"absent-primary-{seed}.npz") as state:
            draws.extend(
                state["draws_3000"][:, 0].astype(float) * state["sd"][0]
                + state["mean"][0]
            )
    datasets = [
        (measured, "#215e74", "TRANSFORM (63)"),
        (uk, "#7f8c8e", "UK sample (17)"),
        (draws, "#b85433", "ParticleGAN"),
    ]
    for values, color, name in datasets:
        x = np.sort(values)
        cdf.step(
            np.r_[-260, x, 260],
            np.r_[0, np.arange(1, len(x) + 1) / len(x), 1] * 100,
            where="post",
            color=color,
            lw=2,
            label=name,
        )
    cdf.set(
        xlabel="Change in six-minute walk distance (m)",
        ylabel="Cumulative share (%)",
        ylim=(-2, 102),
        xlim=(-245, 250),
    )
    cdf.set_title(
        "Six-month outcomes and UK forecasts", loc="left", fontweight="bold", pad=12
    )
    cdf.legend(
        handles=[Line2D([0], [0], color=c, lw=2, label=l) for _, c, l in datasets],
        loc="upper center",
        bbox_to_anchor=(0.48, -0.20),
        frameon=False,
        ncol=3,
        fontsize=8.5,
        columnspacing=0.95,
    )
    for ax in [bars, cdf]:
        ax.spines[["top", "right"]].set_visible(False)
        ax.spines[["bottom", "left"]].set_color("#abb7ba")
        ax.tick_params(length=0, pad=5)
    fig.suptitle(
        "Valve recipients varied much more than the joint model predicted",
        x=0.045,
        ha="left",
        fontsize=16,
        fontweight="bold",
    )
    fig.savefig(output, dpi=155, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", nargs="?", default=str(HERE / "valve_walking.png"))
    figure(p.parse_args().output)

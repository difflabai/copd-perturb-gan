"""Compare measured walking responses with frozen forecasts in the external groups."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter

from source import HERE


def plot(path):
    observed = (
        pd.read_csv(HERE / "external.csv")
        .set_index("group")
        .loc[["very_low", "higher", "impact"]]
    )
    scores = pd.read_csv(HERE / "scores.csv").query("shape=='entropy'")
    pg = scores.query(
        "source=='elective' and method=='gan_conditional' and step==3000 and mass==.05 and seed=='both' and variant=='primary'"
    ).iloc[0]
    uk = scores.query("source=='uk' and method=='empirical' and slope==0").iloc[0]
    adjusted = scores.query("source=='uk' and method=='empirical' and slope==-.3").iloc[
        0
    ]
    x = np.arange(3)
    fig, (left, right) = plt.subplots(1, 2, figsize=(9.8, 4.3), layout="constrained")
    labels = ["Germany\n≤140 m", "Germany\n>140–450 m", "IMPACT\n≥150 m"]
    for ax in (left, right):
        ax.set_xticks(x, labels)
        ax.set_xlim(-0.45, 2.45)
        ax.spines[["right", "top"]].set_visible(False)
        ax.grid(axis="y", lw=0.65, alpha=0.26)
        ax.set_axisbelow(True)
    rate = observed.probability.to_numpy()
    left.errorbar(
        x - 0.15,
        rate,
        yerr=np.vstack((rate - observed.wilson_lo, observed.wilson_hi - rate)),
        color="#234f58",
        fmt="o",
        capsize=3,
        label="Measured",
        ms=7,
    )
    right.plot(x - 0.15, observed.mean_change_m, "o", color="#234f58", ms=7)
    for data, label, marker, col, off in [
        (pg, "Conditional ParticleGAN", "x", "#b34c32", -0.05),
        (uk, "UK empirical", "s", "#717d9e", 0.07),
        (adjusted, "UK baseline-adjusted", "^", "#668435", 0.18),
    ]:
        left.plot(
            x + off,
            [data.low_rate, data.higher_rate, data.impact_rate],
            marker,
            ls="",
            color=col,
            label=label,
            ms=7,
        )
        right.plot(
            x + off,
            [data.low_mean_m, data.higher_mean_m, data.impact_mean_m],
            marker,
            ls="",
            color=col,
            ms=7,
        )
    left.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    left.set(ylim=(0, 1.075), title="Gained at least 26 metres")
    right.set(ylim=(0, 153), title="Mean change in six-minute walk", ylabel="Metres")
    handles, legend = left.get_legend_handles_labels()
    order = [
        legend.index(k)
        for k in [
            "Measured",
            "Conditional ParticleGAN",
            "UK empirical",
            "UK baseline-adjusted",
        ]
    ]
    fig.legend(
        [handles[i] for i in order],
        [legend[i] for i in order],
        loc="outside lower center",
        ncol=4,
        frameon=False,
    )
    fig.savefig(path, dpi=155, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    plot(p.parse_args().output)

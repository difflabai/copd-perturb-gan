"""Show paired changes from practice and the frozen predictions for held patients."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from chairs import HERE, baseline, paired


def plot(cache, output):
    d = paired(cache, baseline(cache))
    d["x"] = d.standard_reps - d.rep_corr_0
    d["y"] = d.adjusted_reps - d.rep_corr_0
    count = d.groupby(["x", "y"], as_index=False).size()
    f = pd.read_csv(HERE / "forecasts.csv").query("method=='primary_3000'")
    h = (
        d[d.held]
        .merge(f[["record_id", "reps"]], on="record_id", suffixes=("", "_forecast"))
        .sort_values(["reps", "record_id"])
    )
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.4))
    left, right = axes
    lo = min(d.x.min(), d.y.min()) - 1
    hi = max(d.x.max(), d.y.max()) + 1
    left.plot([lo, hi], [lo, hi], color="#c5c9cb", lw=1, zorder=0)
    left.axvline(2.5, color="#647581", lw=1, ls="--")
    left.axhline(2.5, color="#647581", lw=1, ls="--")
    cross = count.x.ge(3) != count.y.ge(3)
    for flag, color, label in [
        (False, "#216668", "Same classification"),
        (True, "#ad5229", "Different classification"),
    ]:
        g = count[cross == flag]
        left.scatter(g.x, g.y, s=24 * g["size"], color=color, label=label, zorder=3)
    left.set(
        xlim=(lo, hi),
        ylim=(lo, hi),
        xlabel="46 cm chair − practice (rises)",
        ylabel="Adjusted chair − practice (rises)",
    )
    left.set_aspect("equal", adjustable="box")
    left.set_title(
        "Gain of at least three rises", loc="left", fontweight="bold", fontsize=12
    )
    left.legend(loc="upper left", fontsize=8, frameon=False)
    pos = np.arange(1, len(h) + 1)
    right.axhline(0, color="#8a969b", lw=1)
    right.vlines(
        pos,
        np.minimum(h.reps, h.reps_forecast),
        np.maximum(h.reps, h.reps_forecast),
        color="#c2caca",
        linewidth=1,
    )
    right.scatter(pos, h.reps, s=24, label="Measured", color="#216668")
    right.scatter(
        pos, h.reps_forecast, s=20, label="ParticleGAN", color="#ad5229", marker="D"
    )
    right.set_title(
        "Forecasts for 23 held patients", loc="left", fontweight="bold", fontsize=12
    )
    right.set(
        xlabel="Patients ordered by measured difference",
        ylabel="Adjusted chair − 46 cm chair (rises)",
    )
    right.legend(frameon=False, fontsize=8, loc="upper left")
    for ax in axes:
        ax.spines[["right", "top"]].set_visible(False)
    fig.subplots_adjust(left=0.09, right=0.98, top=0.88, bottom=0.16, wspace=0.35)
    fig.savefig(output, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("output", nargs="?", type=Path, default=HERE / "chairs.png")
    a = p.parse_args()
    plot(a.cache, a.output)

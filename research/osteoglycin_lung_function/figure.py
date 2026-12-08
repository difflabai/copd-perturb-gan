"""Plot external donor measurements and correlations between regions of individual lungs."""

import argparse
import io

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from inputs import HERE
from PIL import Image


def main(write):
    plt.rcParams.update(
        {"font.size": 10, "axes.spines.right": False, "axes.spines.top": False}
    )
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.3), constrained_layout=True)
    data = pd.read_csv(HERE / "clinical.csv")
    data = data.loc[~data.calibration].dropna(subset=["fev1_post"])
    rng = np.random.default_rng(537)
    colors = ["#39778b", "#b65332"]
    for i, (p, t) in enumerate(data.groupby("platform")):
        pos = t.quartile + 1 + (i - 0.5) * 0.21
        axes[0].scatter(
            pos + rng.uniform(-0.07, 0.07, len(t)),
            t.fev1_post,
            s=18,
            alpha=0.62,
            color=colors[i],
            label=f"{p} (n={len(t)})",
            linewidth=0,
        )
        med = t.groupby("quartile").fev1_post.median()
        axes[0].scatter(
            med.index + 1 + (i - 0.5) * 0.21,
            med,
            marker="_",
            s=110,
            color=colors[i],
            linewidth=2.5,
        )
    axes[0].axhline(50, linestyle=":", color="#5e6770", linewidth=1)
    axes[0].set(
        xlabel="Lung OGN quartile",
        ylabel="FEV₁ after bronchodilator (% predicted)",
        xticks=[1, 2, 3, 4],
        title="Airflow in held-out COPD donors",
    )
    axes[0].legend(frameon=False, fontsize=8)
    r = pd.read_csv(HERE / "within_lung.csv").query("copd == 1")
    for i, v in enumerate(r.itertuples()):
        axes[1].plot([v.rho, v.slice_partial_rho], [i, i], color="#a2a8a8", zorder=1)
    axes[1].scatter(r.rho, np.arange(len(r)), label="Unadjusted", c=colors[0])
    axes[1].scatter(
        r.slice_partial_rho,
        np.arange(len(r)),
        label="Adjusted for slice position",
        marker="s",
        c=colors[1],
    )
    axes[1].axvline(0, linestyle=":", color="#5e6770")
    axes[1].set(
        xlabel="OGN vs. airspace size (rank correlation)",
        yticks=np.arange(len(r)),
        yticklabels=r.donor.astype(str),
        ylabel="COPD donor",
        xlim=(-0.68, 0.73),
        ylim=(5.6, -1.25),
        title="Eight regions per COPD lung",
    )
    axes[1].legend(
        frameon=False,
        fontsize=8,
        loc="upper left",
        ncol=1,
        bbox_to_anchor=(0, 1.01),
        labelspacing=0.2,
    )
    keys = ["GSE173896", "GSE136831"]
    for j, c in enumerate(keys):
        d = pd.read_csv(HERE / f"{c}_fibroblasts.csv").query("fibroblasts >= 20")
        for i, g in enumerate(["Control", "COPD"]):
            t = d.loc[d.disease.eq(g)]
            if c == "GSE136831" or g == "Control":
                t = t.loc[t.smoking_history.eq("yes")]
            pos = j + (i - 0.5) * 0.34
            axes[2].scatter(
                pos + rng.uniform(-0.05, 0.05, len(t)),
                t.ogn_per_10k,
                color=colors[i],
                label=["Smoking controls", "COPD"][i] if j == 0 else None,
                alpha=0.8,
            )
            axes[2].scatter(
                pos,
                t.ogn_per_10k.median(),
                marker="_",
                color="#19252d",
                s=150,
                linewidth=1.8,
            )
    axes[2].set(
        xticks=[0, 1],
        xticklabels=keys,
        xlim=(-0.48, 1.49),
        ylabel="OGN transcripts per 10,000 in fibroblasts",
        title="Fibroblasts by donor",
    )
    axes[2].legend(frameon=False, fontsize=8)
    for ax in axes:
        ax.grid(axis="y", color="#a6b4b7", alpha=0.18)
        ax.set_axisbelow(True)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=155)
    plt.close(fig)
    path = HERE / "human_measurements.png"
    if write:
        path.write_bytes(buf.getvalue())
    else:
        np.testing.assert_array_equal(
            np.asarray(Image.open(buf)), np.asarray(Image.open(path))
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    main(p.parse_args().write)

"""Draw the external randomized risks and the frozen pilot predictions."""

import csv
import json

import matplotlib.pyplot as plt
from forecast import ROOT
from matplotlib.ticker import PercentFormatter


def main():
    results = json.loads((ROOT / "results.json").read_text())
    with (ROOT / "curves.csv").open() as stream:
        rows = [
            r
            for r in csv.DictReader(stream)
            if r["endpoint"] == "severe" and r["raster"] == "pdf"
        ]
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4.25), layout="constrained")
    for color, arm, label in [
        ("#bf5619", "denervation", "Denervation"),
        ("#146772", "sham", "Sham"),
    ]:
        left.plot(
            [int(r["day"]) for r in rows],
            [float(r[arm]) for r in rows],
            color=color,
            lw=2,
            label=label,
        )
    left.set(
        title="Hospitalization in AIRFLOW-3",
        xlabel="Days since procedure",
        ylabel="Patients with a first severe flare",
    )
    left.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    left.set(xlim=(0, 365), ylim=(0, 0.25), xticks=[0, 90, 180, 270, 365])
    left.legend(frameon=False, loc="upper left")
    methods = [
        ("source_strata", "Pilot, adjusted for history"),
        ("primary", "ParticleGAN, primary"),
        ("challenger", "ParticleGAN, challenger"),
        ("source_overall", "Pilot, all participants"),
        ("same_as_sham", "Equal risk"),
        ("measured", "AIRFLOW-3, measured"),
    ]
    for i, (name, label) in enumerate(methods):
        observed = name == "measured"
        val = (
            results["timing"]["severe_pdf"]["365"]["risk_difference"]
            if observed
            else results["scores"][name]["difference"]
        ) * 100
        color = "#bf5619" if observed else "#146772"
        right.scatter(
            val,
            i,
            color=color,
            s=60 if observed else 34,
            marker="D" if observed else "o",
            zorder=3,
        )
        right.annotate(
            f"{val:+.1f}" if val else "0",
            (val, i),
            xytext=(7, -3),
            textcoords="offset points",
            size=9,
        )
    right.set_yticks(range(len(methods)), [label for _, label in methods])
    right.tick_params(axis="y", length=0)
    right.invert_yaxis()
    right.axvline(0, color="#777777", lw=0.8)
    right.set(
        xlim=(-33, 16),
        title="One-year treatment difference",
        xlabel="Additional patients hospitalized per 100 treated",
    )
    for ax in [left, right]:
        ax.grid(axis="x", color="#dedede", linewidth=0.6)
        ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(ROOT / "hospitalization.png", dpi=155)
    plt.close(fig)


if __name__ == "__main__":
    main()

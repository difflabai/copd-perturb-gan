"""Plot the published COPD outcomes beside the two frozen forecasts."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent


def draw():
    clinical = json.loads((ROOT / "clinical.json").read_text())
    results = json.loads((ROOT / "results.json").read_text())
    forecast = json.loads((ROOT / "forecasts.json").read_text())
    fig, (walk, safety) = plt.subplots(1, 2, figsize=(10.4, 4.4))
    fig.subplots_adjust(left=0.19, right=0.97, bottom=0.26, top=0.76, wspace=0.75)
    ink, green, blue = "#273949", "#117467", "#537895"
    fig.suptitle(
        "Inhaled treprostinil in COPD-associated pulmonary hypertension",
        x=0.05,
        y=0.96,
        ha="left",
        fontsize=16,
        weight="bold",
        color=ink,
    )
    walk.set_title("Six-minute walking distance", loc="left", fontsize=13, pad=12)
    lo, hi = results["external"]["crossover_drug"]["primary"]["feasible_means_outer"]
    walk.plot([lo, hi], [2, 2], color=blue, linewidth=4, solid_capstyle="butt")
    walk.plot([lo, hi], [2, 2], "|", color=blue, markersize=11)
    walk.annotate(
        f"+{lo:.1f} to +{hi:.1f} m", ((lo + hi) / 2, 2.17), ha="center", color=blue
    )
    for pos, group in [(1, "drug"), (0, "placebo")]:
        val = clinical["walk"][f"crossover_{group}"]["change_mean"]
        walk.scatter(val, pos, color=green if pos else ink, s=42, zorder=3)
        walk.annotate(
            f"{val:.1f} m",
            (val, pos),
            xytext=(8, 0),
            textcoords="offset points",
            va="center",
        )
    walk.axvline(0, color="#becad0", ls=":", lw=1, zorder=0)
    walk.set(
        xlim=(-12, 34),
        ylim=(-0.45, 2.65),
        xticks=[-10, 0, 10, 20, 30],
        yticks=[2, 1, 0],
        yticklabels=["Drug forecast", "Drug · 38 walks", "Placebo · 42 walks"],
        xlabel="Mean change at 12 weeks (m)",
    )
    safety.set_title("Serious adverse events", loc="left", fontsize=13, pad=12)
    groups = ["Treprostinil", "Placebo"]
    counts = [clinical["safety"][g][:2] for g in groups]
    observed = np.array([e / n * 100 for e, n in counts])
    safety.bar([0, 1], observed, width=0.55, color=[green, ink])
    for i, (e, n) in enumerate(counts):
        safety.text(
            i,
            observed[i] / 2,
            f"{e}/{n}\n{observed[i]:.1f}%",
            ha="center",
            va="center",
            color="white",
            weight="bold",
        )
    risks = np.array(forecast["safety"]["primary_hard"]) * 100
    assert risks[0] == risks[1]
    safety.axhline(risks[0], color=blue, lw=2, ls="--")
    safety.text(
        0.55,
        risks[0] + 1.1,
        f"Forecast {risks[0]:.1f}%",
        ha="left",
        color=blue,
        fontsize=9,
    )
    safety.set(
        ylim=(0, 34),
        xlim=(-0.55, 1.55),
        xticks=[0, 1],
        xticklabels=["Drug", "Placebo"],
        yticks=[0, 10, 20, 30],
        ylabel="Participants with ≥1 event (%)",
    )
    for ax in (walk, safety):
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_color("#a7b7c0")
        ax.tick_params(axis="both", length=0, pad=6, labelsize=9)
    fig.text(
        0.05,
        0.10,
        "Walk forecast spans the possible baseline group mixes in the crossover sample. It describes change on treatment.",
        fontsize=9,
        color=ink,
    )
    fig.text(
        0.05,
        0.055,
        "Safety counts cover both PERFECT designs. Of 76 randomized participants, 48 received both treatments.",
        fontsize=9,
        color=ink,
    )
    fig.savefig(ROOT / "decision.png", dpi=165)
    plt.close(fig)


if __name__ == "__main__":
    draw()

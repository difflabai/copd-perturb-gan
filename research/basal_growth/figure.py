"""Plot paired results and hits from the five slots given to each ranking."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent


def main():
    pairs = pd.read_csv(HERE / "assay_pairs.csv").set_index("entry")
    validation = pd.read_csv(HERE / "confirmation.csv").set_index("entry")
    scored = (
        pd.read_csv(HERE / "metrics.csv").query("panel=='matched'").set_index("method")
    )
    fig, (left, right) = plt.subplots(
        1, 2, figsize=(10, 4.35), gridspec_kw={"width_ratios": [1, 1.15]}
    )
    left.scatter(
        pairs.donor1,
        pairs.donor2a,
        s=10,
        alpha=0.45,
        color="#8799a5",
        linewidths=0,
        rasterized=True,
    )
    for positive, c, marker, label in [
        (False, "#ab5938", "x", "No growth increase on repurchase"),
        (True, "#0b6b65", "o", "Growth increased on repurchase"),
    ]:
        pts = pairs.loc[
            validation.index[validation.repurchase_increased_growth == positive]
        ]
        left.scatter(
            pts.donor1, pts.donor2a, s=45, marker=marker, color=c, label=label, zorder=5
        )
    for axis in (left.axvline, left.axhline):
        axis(1.96, ls="--", lw=1, color="#586069")
    left.set_xlabel("Donor 1 growth Z score")
    left.set_ylabel("Emphysema donor 2a growth Z score")
    left.set_title(
        "Two donors, 1,277 library entries", loc="left", fontsize=11, fontweight="bold"
    )
    left.legend(loc="upper left", bbox_to_anchor=(0, -0.18), frameon=False, fontsize=8)
    methods = [
        "donor1",
        "primary",
        "empirical",
        "growth_primary_3000",
        "structure_ridge",
        "structure_plus_at2",
    ]
    rows = scored.loc[methods]
    labels = [
        "First donor’s measurement",
        "Alveolar ParticleGAN",
        "Measured alveolar RNA direction",
        "Growth ParticleGAN",
        "Structure ridge",
        "Structure ridge + alveolar score",
    ]
    y = np.arange(len(rows))
    right.barh(
        y,
        rows.picked_hits,
        color=["#126e67", "#344e71", "#8799a5", "#344e71", "#8799a5", "#8799a5"],
        height=0.53,
    )
    for pos, num in enumerate(rows.picked_hits):
        right.text(num + 0.06, pos, str(num), ha="left", va="center", fontsize=9)
    right.set_yticks(y, labels, fontsize=8)
    right.invert_yaxis()
    right.set_xlim(0, 5.35)
    right.set_xticks(range(6))
    right.set_xlabel("Growth hits in five choices")
    right.set_title(
        "160 compounds with COPD forecasts", loc="left", fontsize=11, fontweight="bold"
    )
    for ax in (left, right):
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(length=3)
    fig.tight_layout(w_pad=2)
    fig.savefig(
        HERE / "growth_and_choices.png", dpi=170, bbox_inches="tight", facecolor="white"
    )
    plt.close(fig)


if __name__ == "__main__":
    main()

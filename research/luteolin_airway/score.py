"""Score frozen scratch estimates against manual widths and figure 2B means."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from fields import CONDITIONS, HERE, HOURS, STEP, field, source, table

# Native figure 2B marker-center pixel estimates. Vehicle in the archived
# files denotes the paper's unsupplemented control. y=655.5 and y=218.0 are
# 0% and 100%. All four arms share an imposed 100% baseline.
AXIS_ZERO, AXIS_HUNDRED = 655.5, 218.0
MARKERS = {
    0: (218, 300, 383, 655.5),
    10: (218, 258, 315, 616),
    30: (218, 239, 276, 397),
    50: (218, 213, 254, 382),
}
X_MARKERS = (1187, 1272, 1356, 1864)


def summarize_width(rows):
    result = rows.groupby(["condition", "hour"], as_index=False).width.mean()
    base = result.query("hour == 0").set_index("condition").width
    result["remaining_pct"] = 100 * result.width / result.condition.map(base)
    return result


def read_group():
    return pd.DataFrame(
        [
            (dose, hour, x, y, 100 * (AXIS_ZERO - y) / (AXIS_ZERO - AXIS_HUNDRED))
            for dose, positions in MARKERS.items()
            for hour, x, y in zip(HOURS, X_MARKERS, positions)
        ],
        columns=["dose_uM", "hour", "source_x", "source_y", "remaining_pct"],
    )


def score(edges, areas, manual, group):
    rows = []
    reference = summarize_width(manual).query("condition == 'luteolin' and hour > 0")
    target = reference.set_index("hour").remaining_pct
    group_target = (
        group.query("dose_uM == 50 and hour > 0").set_index("hour").remaining_pct
    )
    for method, model in edges.groupby("method"):
        calc_area = model.groupby(["condition", "hour"]).width.sum() * STEP
        frozen = (
            areas[areas.method == method].set_index(["condition", "hour"]).sort_index()
        )
        np.testing.assert_array_equal(calc_area, frozen.open_pixels)
        outcome = frozen.xs("luteolin").loc[list(HOURS[1:]), "remaining_pct"]
        # Secondary sensitivity excludes the bottom 20 px of every ROI,
        # where a fragment of the scale annotation can enter some fields.
        cropped = summarize_width(model[model.y < 268])
        cropped = cropped.query("condition == 'luteolin' and hour > 0").set_index(
            "hour"
        )
        rows.append(
            {
                "method": method,
                "followup_fields": len(outcome),
                "mae_vs_manual_pp": (outcome - target).abs().mean(),
                "mae_vs_published_mean_pp": (outcome - group_target).abs().mean(),
                "cropped_6h_remaining_pct": cropped.at[6, "remaining_pct"],
                "max_crop_change_pp": (cropped.remaining_pct - outcome).abs().max(),
            }
        )
    return pd.DataFrame(rows)


def plot(cache, edges, manual, group, areas, path):
    image = source(cache, 2)
    blue, orange = "#14648a", "#b34318"
    fig = plt.figure(figsize=(10.8, 6.7), layout="constrained")
    grid = fig.add_gridspec(2, 6, height_ratios=[0.78, 1.3])
    for i, hour in enumerate((0, 6, 24)):
        ax = fig.add_subplot(grid[0, 2 * i : 2 * i + 2])
        ax.imshow(field(image, "luteolin", hour))
        e = edges.query(
            "method == 'primary_3000' and condition == 'luteolin' and hour == @hour"
        )
        m = manual.query("condition == 'luteolin' and hour == @hour")
        for col in ["left", "right"]:
            ax.plot(e[col], e.y, color="#2fe4fa", lw=1.7)
            ax.scatter(
                m[col], m.y, s=20, c="#ffbd37", edgecolor="#301a08", linewidth=0.45
            )
        ax.set_title(f"50 µM luteolin · {hour} h", loc="left", fontsize=12)
        ax.axis("off")
    left, right = [fig.add_subplot(grid[1, i : i + 3]) for i in (0, 3)]
    for dose, label, color in [(0, "Control", blue), (50, "50 µM luteolin", orange)]:
        g = group[group.dose_uM == dose]
        left.plot(g.hour, g.remaining_pct, "o-", color=color, label=label)
    m = summarize_width(manual).query("condition == 'luteolin'")
    right.plot(m.hour, m.remaining_pct, "o-", color=orange, label="Manual trace")
    for method, label, color, style in [
        ("primary_3000", "ParticleGAN", blue, "s--"),
        ("texture", "Texture threshold", "#615675", "^:"),
    ]:
        a = areas[(areas.method == method) & (areas.condition == "luteolin")]
        right.plot(a.hour, a.remaining_pct, style, color=color, label=label)
    left.set_title(
        "Published scratch areas · three replicates", loc="left", fontsize=12
    )
    right.set_title("Displayed luteolin fields · one per time", loc="left", fontsize=12)
    for ax in (left, right):
        ax.set(
            xticks=HOURS,
            xlabel="Hours after scratch",
            ylim=(-6, 166),
            ylabel="Open area (% of initial area)",
        )
        ax.grid(axis="y", alpha=0.23)
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(loc="lower center", fontsize=9, frameon=False)
    fig.suptitle("Open wound edges at 50 µM luteolin", x=0.01, ha="left", fontsize=17)
    fig.supxlabel(
        "Cyan lines = ParticleGAN edges    •    Gold dots = manual edges\n"
        "Images adapted from Hoser et al. (2024), Figure 2D, CC BY 4.0.",
        fontsize=10,
    )
    fig.savefig(path, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    p.add_argument("--plot", type=Path)
    a = p.parse_args()
    edges = pd.read_csv(HERE / "boundaries.csv")
    areas = pd.read_csv(HERE / "areas.csv")
    manual = pd.read_csv(HERE / "manual_edges.csv")
    for frame in [edges, manual]:
        assert frame.left.between(0, 648).all() and frame.right.between(0, 648).all()
        assert (frame.right >= frame.left).all()
        frame["width"] = frame.right - frame.left
    assert set(manual.condition) == set(CONDITIONS)
    for key, sample in manual.groupby(["condition", "hour"]):
        np.testing.assert_array_equal(sample.y, np.arange(18, 288, 36))
    assert len(manual.groupby(["condition", "hour"])) == 8
    group = read_group()
    table("published_markers.csv", group, a.write)
    table("manual_areas.csv", summarize_width(manual), a.write)
    table("scores.csv", score(edges, areas, manual, group), a.write)
    if a.plot:
        plot(a.cache, edges, manual, group, areas, a.plot)

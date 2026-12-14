"""Draw the episode decomposition and first-event comparison."""

import argparse
from io import BytesIO

import matplotlib as mpl
import pandas as pd

mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

from survival import HERE

ink = "#153348"
dim = "#466277"
green = "#007368"
orange = "#9e491d"
grey = "#d9e3e8"


def graphic():
    curves = pd.read_csv(HERE / "curves.csv").query("endpoint=='treated'")
    tab = (
        pd.read_csv(HERE / "counts.csv").query("endpoint=='treated'").set_index("type")
    )
    outcome = (
        pd.read_csv(HERE / "contrasts.csv")
        .query("endpoint=='treated'")
        .set_index("metric")
        .loc["days700"]
    )
    share = (
        tab.loc["additional", "difference_per100"]
        / tab.loc["all episodes", "difference_per100"]
    )
    mpl.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "text.color": ink,
            "xtick.color": dim,
            "ytick.color": dim,
            "axes.edgecolor": grey,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
        }
    )
    fig = plt.figure(figsize=(12, 6.25), dpi=155, facecolor="white")

    def note(x, y, s, n=10, c=dim, b=False):
        return fig.text(x, y, s, fontsize=n, weight="bold" if b else "normal", color=c)

    note(
        0.048,
        0.929,
        "COPD     /     RANDOMIZED TRIAL IN CHINA     /     SECONDARY ANALYSIS",
        10,
        green,
        True,
    )
    note(
        0.046,
        0.848,
        "Most of the gap in treated flare-ups came after the first",
        21,
        ink,
        True,
    )
    note(
        0.048,
        0.786,
        "Acetylcysteine (NAC) versus placebo over two years in people with mild to moderate COPD",
        13,
    )
    note(0.048, 0.685, "Observed episodes per 100 people", 14, ink, True)
    note(0.557, 0.685, "Chance of a first treated episode", 14, ink, True)
    note(
        0.048,
        0.634,
        "Full follow-up, with each person counted once at most in “first”",
        9,
    )
    note(0.557, 0.634, "Kaplan–Meier estimate through day 700", 9)
    ax = fig.add_axes([0.137, 0.289, 0.336, 0.296])
    ax.set_xlim(0, 78)
    ax.set_ylim(-0.55, 1.55)
    ax.set_xticks([0, 20, 40, 60])
    ax.set_yticks([])
    ax.tick_params(length=0, pad=7)
    ax.grid(axis="x", color=grey, zorder=0)
    for j, (group, col, n) in enumerate(
        [("Placebo", "control_per100", 460), ("NAC", "NAC_per100", 464)]
    ):
        y = 1 - j
        s, t = tab.loc["first", col], tab.loc["additional", col]
        ax.text(-3, y, group + "\n" + f"n = {n}", ha="right", va="center", fontsize=11)
        for v, x, c, tag in [(s, 0, ink, "First"), (t, s, green, "Later")]:
            ax.barh(y, v, 0.69, left=x, color=c, zorder=2)
            ax.text(
                x + v / 2,
                y,
                tag + f"\n{v:.1f}",
                color="white",
                ha="center",
                va="center",
                weight="bold",
                fontsize=10,
                linespacing=1.35,
            )
        ax.text(s + t + 1.6, y, f"{s + t:.1f}", va="center", fontsize=11, weight="bold")
    ax = fig.add_axes([0.60, 0.289, 0.348, 0.296])
    ax.set_xlim(0, 700)
    ax.set_ylim(0, 0.42)
    ax.set_xticks([0, 180, 365, 540, 700], ["0", "180", "365", "540", "700 days"])
    ax.set_yticks([0, 0.1, 0.2, 0.3, 0.4])
    ax.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
    ax.grid(axis="y", color=grey)
    ax.tick_params(length=0, pad=7)
    for arm, color, style, y in [
        ("placebo", orange, "--", 0.245),
        ("NAC", green, "-", 0.18),
    ]:
        s = curves[curves.arm.eq(arm)]
        ax.step(s.day, s.risk, where="post", c=color, ls=style, lw=2)
        ax.text(
            689,
            y,
            f"{arm.capitalize() if arm != 'NAC' else arm}  {s.risk.iloc[-1]:.1%}",
            ha="right",
            va="center",
            fontsize=10,
            color=color,
            weight="bold",
            bbox={"fc": "white", "ec": "none", "pad": 0.1},
        )
    note(
        0.048,
        0.175,
        f"{share:.0%} of the crude difference came from later episodes.",
        11,
        green,
        True,
    )
    note(
        0.557,
        0.175,
        f"{outcome.difference:.0f} more days before a first episode on average.",
        11,
        ink,
        True,
    )
    note(0.048, 0.131, "These counts ignore differences in time observed.", 10)
    note(
        0.557,
        0.131,
        f"95% interval from {abs(outcome.low):.0f} fewer to {outcome.high:.0f} more days.",
        10,
    )
    fig.add_artist(plt.Line2D([0.048, 0.95], [0.095, 0.095], color=grey, lw=1))
    note(
        0.048,
        0.047,
        "Zhou et al., Nature Communications (2024), Fig. 4 overall counts and Supplementary Fig. 2. Two subgroup sums differ. Both primary outcomes missed.",
        8.6,
    )
    b = BytesIO()
    fig.savefig(b, format="png", metadata={"Software": "Matplotlib"})
    plt.close(fig)
    return b.getvalue()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    dest = HERE / "episodes.png"
    if p.parse_args().write:
        dest.write_bytes(graphic())
    elif dest.read_bytes() != graphic():
        raise ValueError("Graphic differs, check versions and fonts")

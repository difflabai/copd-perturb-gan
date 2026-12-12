"""Show both severe episode rates and the chance a person had any severe episode."""

import argparse
from io import BytesIO
from pathlib import Path

import matplotlib as mpl
import pandas as pd

mpl.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import FixedFormatter, FixedLocator, NullLocator

HERE = Path(__file__).resolve().parent
INK = "#102f43"
DIM = "#415d70"
BLUE = "#116993"
GOLD = "#9c431d"
GREY = "#d9e3e8"


def graphic():
    mpl.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "text.color": INK,
            "axes.labelcolor": INK,
            "xtick.color": DIM,
            "ytick.color": INK,
            "axes.spines.left": False,
            "axes.spines.right": False,
            "axes.spines.top": False,
            "axes.spines.bottom": False,
        }
    )
    obs = pd.read_csv(HERE / "effects.csv")
    baseline = obs[
        (obs.cohort == "Main")
        & (obs.strategy == "assigned")
        & (obs.scale == "rate ratio")
    ].set_index(["grade", "arm"])
    risks = pd.read_csv(HERE / "risks.csv")
    risks = risks[
        (risks.cohort == "Main") & risks.measure.str.startswith("at least one ")
    ].copy()
    risks["grade"] = risks.measure.str.removeprefix("at least one ")
    risks = risks.set_index(["grade", "arm"])
    assert baseline.index.equals(risks.index) and len(baseline) == 4
    fig = plt.figure(figsize=(12.8, 7.5))

    def label(x, y, s, z=12, c=INK, w="normal", ha="left"):
        fig.text(x, y, s, ha=ha, va="center", fontsize=z, color=c, fontweight=w)

    label(
        0.055,
        0.944,
        "COPD    /    PILASTER    •    MAIN COHORT    /    52 WEEKS",
        10.6,
        BLUE,
        "bold",
    )
    label(
        0.055, 0.87, "No clear reduction in flare-ups with tanimilast", 24, INK, "bold"
    )
    label(
        0.055,
        0.807,
        "All three groups continued inhaled triple therapy. Both dose comparisons share one placebo group.",
        12.6,
        DIM,
    )
    label(0.055, 0.716, "Outcome and dose", 12, INK, "bold")
    label(0.338, 0.716, "Adjusted event rate ratio", 12, INK, "bold")
    label(0.679, 0.716, "Extra people affected per 1,000", 12, INK, "bold")
    label(0.055, 0.672, "Daily total in µg", 10.7, DIM)
    label(0.338, 0.672, "Counts repeat attacks", 10.7, DIM)
    label(0.679, 0.672, "Counts each person once, unadjusted", 10.7, DIM)
    top = 0.622
    bottom = 0.246
    a = fig.add_axes([0.338, bottom, 0.286, top - bottom])
    b = fig.add_axes([0.679, bottom, 0.273, top - bottom])
    a.set_xscale("log")
    for ax, ref, lo, hi, loc, ticks in [
        (a, 1, 0.74, 2.37, [0.8, 1, 1.5, 2], ["0.8", "1", "1.5", "2"]),
        (b, 0, -62, 62, [-60, -30, 0, 30, 60], ["−60", "−30", "0", "+30", "+60"]),
    ]:
        ax.set_xlim(lo, hi)
        ax.set_ylim(-0.55, 4.75)
        ax.set_yticks([])
        ax.xaxis.set_major_locator(FixedLocator(loc))
        ax.xaxis.set_major_formatter(FixedFormatter(ticks))
        ax.xaxis.set_minor_locator(NullLocator())
        ax.tick_params(axis="x", length=0, labelsize=10.2, pad=8)
        ax.axvline(ref, color=INK, linewidth=1.15, zorder=0)
        for x in loc:
            if x != ref:
                ax.axvline(x, color=GREY, linewidth=0.75, zorder=0)
        ax.axhline(2.1, color=GREY, linewidth=1)
    for i, (key, r) in enumerate(baseline.iterrows()):
        y = [4.04, 3.02, 1.08, 0.06][i]
        yf = bottom + (y + 0.55) / 5.3 * (top - bottom)
        c = BLUE if i < 2 else GOLD
        if not i % 2:
            label(
                0.055,
                yf + 0.046,
                ["Moderate or severe", "Severe only"][i // 2],
                12,
                c,
                "bold",
            )
        d = risks.loc[key]
        label(0.073, yf, f"{key[1]:,} µg", 11.1, INK)
        label(0.161, yf, f"{d.x:,} / {d.n:,} people", 10.3, DIM)
        for axis, point, l, h, display in [
            (a, r.estimate, r.lower, r.upper, f"{r.estimate:.2f}"),
            (b, d.gap_pp * 10, d.lower * 10, d.upper * 10, f"{d.gap_pp * 10:+.0f}"),
        ]:
            axis.plot([l, h], [y, y], color=c, lw=2.2, solid_capstyle="round")
            axis.scatter([point], [y], color=c, edgecolors="white", s=106, zorder=3)
            axis.annotate(
                display,
                (point, y),
                ha="center",
                va="bottom",
                xytext=(0, 7),
                textcoords="offset points",
                color=c,
                fontsize=10.2,
                fontweight="bold",
                bbox={"facecolor": "white", "pad": 0, "edgecolor": "none"},
            )
    label(
        0.055,
        0.151,
        "Placebo  ·  374 of 1,007 had an attack and 54 had a severe attack. Bars show 95% intervals.",
        11,
        DIM,
    )
    label(
        0.055,
        0.101,
        "Severe attacks required admission or resulted in death. The secondary rate signal merits review. All four risk intervals include zero.",
        10.3,
        INK,
    )
    label(
        0.055,
        0.049,
        "Source    Chiesi CLI-06001AA1-04, pp. 21–23 and 39–40. Absolute differences use unadjusted Newcombe intervals.",
        9.5,
        DIM,
    )
    buf = BytesIO()
    fig.savefig(buf, dpi=149, facecolor="white")
    plt.close(fig)
    return buf.getvalue()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    path = HERE / "attacks.png"
    blob = graphic()
    if a.write:
        path.write_bytes(blob)
    elif path.read_bytes() != blob:
        raise ValueError("Different chart")

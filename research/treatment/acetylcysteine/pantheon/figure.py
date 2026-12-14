"""Draw a shareable summary of the nested-event estimand and the raw-count caveat."""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
ink = "#142e41"
green = "#006e6e"
blue = "#335c9c"
rust = "#984819"
gray = "#435d6c"
light = "#d7e0e6"


def figure():
    with (ROOT / "burden.csv").open() as f:
        rows = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(f)]
    z = rows[-1]
    assert z["day"] == 360
    fig = plt.figure(figsize=(13, 7.65), facecolor="white")

    def text(x, y, s, sz=12, c=ink, **kwargs):
        fig.text(x, y, s, fontsize=sz, color=c, va="center", **kwargs)

    text(0.052, 0.928, "COPD flare-ups after the first attack", 25, weight="bold")
    text(
        0.052,
        0.855,
        "PANTHEON   /   Oral acetylcysteine (NAC) versus placebo   /   482 people per arm in the efficacy analysis",
        12.4,
        gray,
    )
    text(0.052, 0.748, "Gap per 100 people", 15, weight="bold")
    text(0.052, 0.695, "Estimated events on placebo minus NAC", 11.5, gray)
    x = [v["day"] for v in rows]
    a = fig.add_axes([0.083, 0.287, 0.366, 0.36])
    a.set_ylim(-1, 20)
    a.set_xlim(18, 390)
    a.set_xticks(x)
    a.set_xticklabels([str(int(t)) for t in x])
    a.set_yticks([0, 5, 10, 15, 20])
    a.tick_params(length=0, pad=8, colors=gray, labelsize=10)
    a.grid(axis="y", color=light, lw=0.85)
    a.spines[:].set_visible(False)
    for k, color, marker in [("later", green, "o"), ("first", blue, "s")]:
        y = [v[k + "_gap"] for v in rows]
        a.plot(
            x,
            y,
            color=color,
            marker=marker,
            markersize=7,
            linewidth=2.5,
            markerfacecolor="white",
            markeredgewidth=2.2,
            zorder=4,
        )
        a.text(
            372,
            y[-1],
            f"{y[-1]:.1f}",
            fontsize=11.5,
            va="center",
            color=color,
            weight="bold",
        )
    a.text(156, 14, "Second + third", color=green, weight="bold", fontsize=11)
    a.text(222, 1.35, "First", color=blue, weight="bold", fontsize=11)
    a.set_xlabel("Days since randomization", labelpad=9, fontsize=11, color=ink)
    text(0.535, 0.748, "Estimated attacks by day 360", 15, weight="bold")
    text(0.535, 0.695, "Up to three per person, reported per 100 people", 11.5, gray)
    col = [0.535, 0.727, 0.841, 0.938]

    def line(y, vals, weight="normal", c=ink, sz=12):
        for i, (p, v) in enumerate(zip(col, vals, strict=True)):
            text(p, y, v, sz, c, ha="left" if not i else "right", weight=weight)

    line(0.615, ["Attack", "NAC", "Placebo", "Gap"], "bold", gray, 11)
    for j, (key, label, color) in enumerate(
        [
            ("first", "First", blue),
            ("second", "Second", green),
            ("third", "Third", green),
            ("capped", "Total", ink),
        ]
    ):
        vals = [f"{z[key + '_' + tag]:.1f}" for tag in ("NAC", "placebo", "gap")]
        line(0.553 - j * 0.061, [label, *vals], "bold" if j == 3 else "normal", color)
    for y in (0.585, 0.404):
        fig.add_artist(
            plt.Line2D(
                [0.535, 0.938],
                [y, y],
                color=light,
                linewidth=1,
                transform=fig.transFigure,
            )
        )
    text(
        0.535,
        0.278,
        f"{z['later_fraction']:.0%} of the estimated gap",
        16,
        green,
        weight="bold",
    )
    text(0.535, 0.228, "came from second and third attacks.", 12, ink)
    fig.add_artist(
        plt.Line2D(
            [0.052, 0.943],
            [0.156, 0.156],
            color=light,
            linewidth=1,
            transform=fig.transFigure,
        )
    )
    text(
        0.052,
        0.111,
        "The trial counted symptoms of any severity. The curves cannot establish fewer hospital admissions.",
        11.6,
        rust,
        weight="bold",
    )
    text(
        0.052,
        0.058,
        "Reanalysis of Zheng et al. (2014), Figure 3. Kaplan–Meier estimates assume independent censoring. Totals use unrounded values.",
        10,
        gray,
    )
    fig.savefig(ROOT / "recurrence.png", dpi=146)
    plt.close(fig)


if __name__ == "__main__":
    figure()

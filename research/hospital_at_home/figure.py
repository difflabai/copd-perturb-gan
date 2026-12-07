"""Plot mortality calibration and randomized patient outcomes."""

import argparse
import io

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
from score import wilson
from study import ROOT, load


def render():
    fig, (ax, bx) = plt.subplots(
        1, 2, figsize=(11.8, 4.5), gridspec_kw={"width_ratios": [1.07, 1]}
    )
    for axis in (ax, bx):
        axis.spines[["top", "right"]].set_visible(False)
        axis.grid(axis="y", color="#e4e7ea", lw=0.7)
        axis.set_axisbelow(True)
    x = np.arange(6)
    forecasts = load("forecasts")
    for key, label, c, ls in [
        ("published", "Derivation rate", "#6b7280", "--"),
        ("primary_3000", "ParticleGAN", "#126b80", "-"),
    ]:
        ax.plot(x, 100 * np.array(forecasts[key]), color=c, ls=ls, label=label, lw=2.3)
    for (group, row), delta, color, marker in zip(
        load("validation").items(),
        [-0.07, 0.07],
        ["#594f95", "#bc612a"],
        ["o", "s"],
        strict=True,
    ):
        n, d = (np.array(row[key]) for key in ["patients", "died"])
        n, d = (np.r_[a[:5], a[5:].sum()] for a in [n, d])
        rates = 100 * d / n
        ci = 100 * np.array([wilson(k, size) for k, size in zip(d, n, strict=True)]).T
        ax.errorbar(
            x + delta,
            rates,
            yerr=[rates - ci[0], ci[1] - rates],
            fmt=marker,
            color=color,
            label={"uk": "UK hospitals", "jamshoro_icu": "Jamshoro ICU"}[group],
            ms=4,
            capsize=2,
            lw=1.1,
        )
    ax.set(
        xticks=x,
        xticklabels=["0", "1", "2", "3", "4", "5–6"],
        xlabel="DECAF score at hospital admission",
        ylabel="In-hospital mortality (%)",
        ylim=(-3, 101),
    )
    ax.set_title(
        "Mortality forecasts by admission score",
        loc="left",
        fontweight="bold",
        fontsize=12,
        pad=12,
    )
    ax.legend(frameon=False, loc="upper left", fontsize=9)
    clinical = load("results")["trial"]
    items = [
        clinical["outcomes"]["readmitted90"],
        clinical["outcomes"]["deaths90"],
        clinical["outcomes"]["ed90"],
        clinical["cat"]["90"]["observed"],
    ]
    bx.axvline(0, ls="--", color="#6b7280", lw=1)
    for y, row in enumerate(items):
        value = 100 * row["difference"]
        lo, hi = 100 * np.array(row["ci"])
        bx.errorbar(
            value,
            y,
            xerr=[[value - lo], [hi - value]],
            fmt="o",
            color="#126b80",
            capsize=4,
            lw=1.7,
        )
    bx.set(
        yticks=range(4),
        yticklabels=["Readmitted", "Died", "Emergency visit", "CAT improved*"],
        ylim=(3.65, -0.65),
        xlim=(-24, 37),
        xlabel="Home minus ward (percentage points)",
    )
    bx.set_title(
        "90-day randomized differences",
        loc="left",
        fontweight="bold",
        fontsize=12,
        pad=12,
    )
    fig.subplots_adjust(left=0.07, bottom=0.23, top=0.90, right=0.975, wspace=0.48)
    fig.text(
        0.07,
        0.036,
        "Bars show 95% intervals.   *Among respondents with COPD Assessment Test measurements.",
        fontsize=9,
        color="#424950",
    )
    out = io.BytesIO()
    fig.savefig(out, format="png", dpi=150, facecolor="white")
    plt.close(fig)
    return out.getvalue()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    path = ROOT / "outcomes.png"
    payload = render()
    if p.parse_args().write:
        path.write_bytes(payload)
    else:
        with Image.open(path) as ref, Image.open(io.BytesIO(payload)) as current:
            np.testing.assert_array_equal(np.asarray(ref), np.asarray(current))

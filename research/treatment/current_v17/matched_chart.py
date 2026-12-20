"""Compare two treatments in two randomized studies on the same measured genes."""

import argparse
from html import escape
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "matched"
PATH = ROOT.parents[2] / "docs/airway-matching.svg"
OBS = [
    ("FOR/BUD", "Budesonide added to formoterol", "Airway brushings · 36 people"),
    ("Sputum", "Azithromycin vs placebo", "Sputum · 24 people"),
]
RULES = ("ParticleGAN", "direct", "compressed")


def panel():
    x = pd.read_csv(DATA / "trial.csv")
    x = x[x.primary & x.panel.eq("common") & x.rule.isin(RULES)]
    if (
        len(x) != 6
        or not x.genes.eq(16619).all()
        or x.duplicated(["key", "rule"]).any()
        or not np.allclose(x.correct - x.other, x.margin)
    ):
        raise ValueError("Different comparison")
    return x.set_index(["key", "rule"])


def render():
    t = panel()
    dark = "#132c40"
    muted = "#3c5264"
    green = "#00685f"
    gold = "#8b4f20"
    blue = "#3f5480"
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="648" height="556" viewBox="0 0 648 556" role="img" aria-labelledby="title desc">',
        '<title id="title">The budesonide response matched better. Azithromycin did not.</title>',
        '<desc id="desc">The simple average separated the medicines better for budesonide. All three methods missed azithromycin. Each interval for sputum crosses zero.</desc>',
        '<rect width="648" height="556" rx="12" fill="#fafcfb"/>',
        '<g font-family="Arial, Helvetica, sans-serif">',
    ]

    def text(x, y, v, size=22, fill=dark, bold=400, anchor="start"):
        svg.append(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{bold}" text-anchor="{anchor}">{escape(v)}</text>'
        )

    def line(x1, y1, x2, y2, c, r=1):
        svg.append(
            f'<path d="M{x1:.2f},{y1:.2f} L{x2:.2f},{y2:.2f}" fill="none" stroke="{c}" stroke-width="{r}" stroke-linecap="round"/>'
        )

    def pos(v):
        if not -0.13 <= v <= 0.16:
            raise ValueError("Revise scale")
        return 363 + 1180 * v

    text(22, 35, "Can we tell the two medicines apart?", 28, dark, 700)
    text(22, 68, "Right of zero favors the medicine actually given.", 22, muted)
    for j, (key, name, tissue) in enumerate(OBS):
        start = 106 + j * 188
        text(22, start, name, 24, dark, 700)
        text(22, start + 28, tissue, 21, muted)
        for tick in [-0.1, 0, 0.1]:
            x = pos(tick)
            line(
                x,
                start + 43,
                x,
                start + 147,
                "#718493" if tick == 0 else "#d8e2e5",
                2 if tick == 0 else 1,
            )
            if j == 1:
                text(
                    x,
                    start + 174,
                    "0" if not tick else f"{tick:+.1f}".replace("-", "−"),
                    20,
                    muted,
                    400,
                    "middle",
                )
        for i, (k, label) in enumerate(
            zip(RULES, ["ParticleGAN", "Average", "Compressed"], strict=True)
        ):
            h = start + 59 + 36 * i
            v = t.loc[(key, k)]
            c = (green if j == 0 else gold) if not i else blue
            text(22, h + 7, label, 22, c, 700 if i == 0 else 400)
            line(pos(v.low), h, pos(v.high), h, c, 4)
            svg.append(
                f'<circle cx="{pos(v.margin):.2f}" cy="{h}" r="8" fill="{c}" stroke="white" stroke-width="1.5"/>'
            )
            text(625, h + 7, f"{v.margin:+.3f}".replace("-", "−"), 22, c, 700, "end")
        if not j:
            line(22, start + 164, 625, start + 164, "#cbd6dd")
    text(22, 508, "Each dot shows the correct match minus the other", 21, muted)
    text(22, 536, "match. Lines show 95% intervals. 16,619 genes.", 21, muted)
    return "\n".join([*svg, "</g>", "</svg>", ""])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true")
    if ap.parse_args().check:
        if PATH.read_text() != render():
            raise ValueError(PATH)
    else:
        PATH.write_text(render())

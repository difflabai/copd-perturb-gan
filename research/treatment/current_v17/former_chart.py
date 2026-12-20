"""Make comparable errors in predicting annual loss legible on a phone."""

import argparse
from html import escape
from pathlib import Path

import pandas as pd

F = Path(__file__).resolve().parent
ROOT = F / "former"
OUT = F.parents[2] / "docs/former.svg"
INK = "#123942"
MUTE = "#48656e"
PG = "#087265"
GRAPE = "#594f93"
COPPER = "#984918"


def svg():
    scores = pd.read_csv(ROOT / "adjusted" / "errors.csv")
    p = scores[(scores.group == "former_copd") & (scores.block == "person")].set_index(
        ["adjustment", "method"], verify_integrity=True
    )
    real = p.loc["original", "ParticleGAN"]
    compare = p.loc["original", "direct"]
    quit = p.loc["quit", "ParticleGAN"]
    dates = scores[
        (scores.group == "former_copd")
        & (scores.method == "ParticleGAN")
        & (scores.block == "third")
        & (scores.adjustment == "quit")
    ].iloc[0]
    if (
        {real.n, compare.n, quit.n, dates.n} != {33}
        or abs(real.mae - compare.mae) > 1
        or dates.mae < dates.compare_mae
    ):
        raise ValueError("Review caption")
    bars = [
        ("Clinical information", real.compare_mae, MUTE),
        ("Plus a simple RNA score", compare.mae, GRAPE),
        ("Plus the ParticleGAN score", real.mae, PG),
        ("Plus ParticleGAN adjusted for quit history", quit.mae, COPPER),
    ]
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="460" height="464" viewBox="0 0 460 464" role="img" aria-labelledby="t d">',
        '<title id="t">How far off were our predictions?</title>',
        '<desc id="d">Mean absolute errors in mL per year. '
        + escape(". ".join(f"{name} {v:.1f}" for name, v, _ in bars))
        + ". Less error is better. All rows use the same 33 people with COPD who had quit smoking.</desc>",
        '<rect width="460" height="464" rx="14" fill="#f1f7f6"/>',
    ]

    def label(y, s, size=16, col=INK, x=20, w=400, end=False):
        lines.append(
            f'<text x="{x}" y="{y}" font-family="Arial, sans-serif" font-weight="{w}" fill="{col}" font-size="{size}" text-anchor="{"end" if end else "start"}">{escape(s)}</text>'
        )

    label(32, "How far off were our predictions?", 23, w=700)
    label(58, "Yearly loss of lung function in 33 former smokers", 16)
    label(84, "Average error in mL per year  ·  Shorter is better", 16, MUTE)
    for i, (name, v, c) in enumerate(bars):
        y = 119 + i * 61
        label(y, name, 16, w=600)
        if not 0 <= v <= 40:
            raise ValueError("Chart range")
        for width, color in [(360, "#dfe9e9"), (9 * v, c)]:
            lines.append(
                f'<rect x="20" y="{y + 10}" width="{width:.2f}" height="16" rx="5" fill="{color}"/>'
            )
        label(y + 24, f"{v:.1f}", 19, c, 437, 700, True)
    label(361, "Each row starts with the same clinical information.", 15, MUTE)
    lines.append('<rect x="12" y="376" width="436" height="76" rx="10" fill="#fff"/>')
    label(398, "We couldn’t separate COPD from quit history.", 17, COPPER, w=700)
    label(419, "After adjustment, the gain disappeared when", 16)
    label(440, "we held out whole periods of sample processing.", 16)
    return "\n".join(lines + ["</svg>", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    if parser.parse_args().check:
        if svg() != OUT.read_text():
            raise ValueError("Chart changed")
    else:
        OUT.write_text(svg())

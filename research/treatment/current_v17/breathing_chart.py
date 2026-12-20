"""Rebuild the chart from measured pool and participant summaries."""

import argparse
from html import escape
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE / "breathing"
OUT = HERE.parents[2] / "docs/breathing.svg"

PAIRS = [
    ("alveolar", "alveolar", "Air sacs"),
    ("airway", "airway", "Airways"),
    ("tissue", "tissue", "Whole sample"),
    ("airway", "former", "Airways · former smokers"),
]
INK = "#123942"
MUTED = "#48656e"
GREEN = "#097267"
PLUM = "#594f93"
AMBER = "#995120"
FILL = "#f1f7f6"


def rows():
    c = pd.read_csv(ROOT / "correlations.csv").set_index(
        ["tissue", "trained_on", "method"], verify_integrity=True
    )
    t = pd.read_csv(ROOT / "inhalers.csv").set_index(
        ["arm", "trained_on", "method"], verify_integrity=True
    )
    out = []
    for state, source, label in PAIRS:
        a, b = [c.loc[state, source, m] for m in ("ParticleGAN", "measured")]
        if (
            a.pools != 10
            or b.pools != 10
            or not np.isfinite([a.mean_rho, b.mean_rho]).all()
            or np.max(np.abs([a.mean_rho, b.mean_rho])) > 1
        ):
            raise ValueError("Bad severity comparison")
        values = []
        for arm in ("FOR/BUD", "fluticasone_6mo"):
            q = t.loc[arm, source, "ParticleGAN"]
            if (
                q.genes != 10487
                or q.resamples != 5000
                or not q.lower <= q.cosine <= q.upper
            ):
                raise ValueError("Trial coverage")
            values.append(
                "Yes" if q.lower > 0 else "Opposite" if q.upper < 0 else "Unclear"
            )
        out.append((label, a.mean_rho, b.mean_rho, *values))
    return out


def svg():
    table = rows()
    lines = []
    add = lines.append

    def label(x, y, value, size=16, bold=0, tone=INK, where="start"):
        w = 700 if bold else 400
        add(
            f'<text x="{x}" y="{y}" fill="{tone}" font-size="{size}" font-weight="{w}" text-anchor="{where}">{escape(value)}</text>'
        )

    title = "Two different tests for a COPD score"
    detail = "Rank agreement with lower lung function in ten pools, ParticleGAN then measured average. Changes in two airway studies toward the group without COPD, added budesonide then fluticasone. "
    detail += " ".join(
        f"{l}. {m:.2f} and {a:.2f}. {b}, {f}." for l, m, a, b, f in table
    )
    add(
        '<svg xmlns="http://www.w3.org/2000/svg" width="696" height="783" viewBox="0 0 464 522" font-family="Arial,sans-serif" role="img" aria-labelledby="title desc">'
    )
    add(f'<title id="title">{title}</title><desc id="desc">{escape(detail)}</desc>')
    add(f'<rect width="464" height="522" rx="12" fill="{FILL}"/>')
    label(18, 32, "Which score tracked worse breathing?", 21, 1)
    label(18, 56, "10 groups of former smokers with COPD", 16, 0, MUTED)
    label(18, 81, "Closer to 1 means a better match.", 15, 0, MUTED)
    label(18, 113, "Training source", 15, 1)
    label(330, 113, "ParticleGAN", 15, 1, GREEN, "middle")
    label(419, 113, "Average", 15, 1, PLUM, "middle")
    for i, (name, m, a, *_) in enumerate(table):
        y = 139 + 33 * i
        if i == 3:
            add('<path d="M18 214H447" stroke="#a0b7b9" stroke-dasharray="4 3"/>')
        label(18, y, name, 16)
        for j, v in enumerate((m, a)):
            x = (285, 379)[j]
            color = (GREEN, PLUM)[j]
            add(
                f'<rect x="{x}" y="{y - 17}" width="78" height="23" rx="4" fill="white"/>'
            )
            add(
                f'<rect x="{x}" y="{y + 3}" width="{max(v, 0) * 78:.2f}" height="4" rx="2" fill="{color}"/>'
            )
            label(x + 39, y - 1, f"{v:.2f}", 16, 1, color, "middle")
    label(18, 284, "Did the inhalers shift the RNA score?", 21, 1)
    label(18, 308, "Toward the group without COPD in airway samples", 16, 0, MUTED)
    label(18, 342, "ParticleGAN score", 15, 1)
    label(291, 342, "Budesonide", 15, 1, INK, "middle")
    label(400, 342, "Fluticasone", 15, 1, INK, "middle")
    for i, (name, _, __, b, f) in enumerate(table):
        y = 369 + 30 * i
        if i == 3:
            add('<path d="M18 441H447" stroke="#a0b7b9" stroke-dasharray="4 3"/>')
        label(18, y, name, 16)
        for x, txt in zip((291, 400), (b, f), strict=True):
            label(x, y, txt, 16, 1, GREEN if txt == "Yes" else AMBER, "middle")
    label(18, 488, "The last row is an extra check. Different trials.", 15, 0, MUTED)
    label(18, 508, "Neither test measures a treatment benefit.", 15, 0, MUTED)
    add("</svg>")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    text = svg()
    if a.check:
        if OUT.read_text() != text:
            raise ValueError("Chart changed")
    else:
        OUT.write_text(text)

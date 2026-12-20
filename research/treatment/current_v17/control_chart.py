"""Show whether two drug labels match the right bronchial RNA measurements."""

import argparse
import html
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2] / "docs" / "airway-controls.svg"
MODELS = [
    ("generated", "ParticleGAN lung"),
    ("bronchial", "Airway control"),
    ("bronchial generated", "Both together"),
    ("A549", "A549 control"),
    ("Repeat", "Lab repeat"),
]


def results():
    source = HERE / "controls"
    raw = pd.read_csv(source / "pairs.csv.gz")
    summary = pd.read_csv(source / "summary.csv")
    records = summary.query(
        "method=='Full' and metric=='Mean' and subset=='All'"
    ).set_index("state", verify_integrity=True)
    rows = []
    for key, label in MODELS:
        score = raw.groupby("series")[key + " / Full / Mean"].mean()
        r = records.loc[key]
        if (
            len(score) != 2
            or not np.allclose(
                [r.ILD1, r.ILD2, r.correct], [*score, score.mean()], atol=1e-12, rtol=0
            )
            or len(raw) != r.pairs
            or not 0 <= r.low <= r.correct <= r.high <= 1
        ):
            raise ValueError("Pairwise values changed")
        rows.append((label, r.correct, r.low, r.high))
    return len(raw), rows


def svg(n, rows):
    title = "Which drug changed the cells?"
    detail = f"{n} pairs at the same concentration."
    alt = (
        detail
        + " "
        + " ".join(
            f"{k} matched {p:.1%}, interval {lo:.1%} to {hi:.1%}."
            for k, p, lo, hi in rows
        )
    )
    s = [
        '<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="t d" viewBox="0 0 440 436" width="660" height="654" font-family="Arial, Liberation Sans, sans-serif">',
        f'<title id="t">{title}</title><desc id="d">{html.escape(alt)}</desc>',
        '<rect width="440" height="436" rx="12" fill="#f4f8f8"/>',
    ]

    def text(a, b, value, size=16, bold=False, ink="#143f47", align="start"):
        s.append(
            f'<text x="{a}" y="{b}" font-size="{size}" text-anchor="{align}" font-weight="{700 if bold else 400}" fill="{ink}">{html.escape(value)}</text>'
        )

    def x(v):
        return round(165 + 198 * v, 2)

    text(15, 34, title, 24, True)
    text(15, 61, detail, 17)
    text(15, 101, "CellGemma input", 16, True)
    for v in [0, 0.5, 1]:
        sx = x(v)
        text(sx, 101, f"{v:.0%}", 14, True, align="middle")
        s.append(
            f'<path d="M{sx} 111 V351" stroke="{("#677e80" if v == 0.5 else "#cfdddd")}" stroke-dasharray="4 4"/>'
        )
    for i, (label, p, low, high) in enumerate(rows):
        cy = 137 + i * 41 if i < 4 else 329
        color = "#08645c" if i == 4 else "#93420e"
        text(15, cy + 5, label, 16, i == 4)
        s.append(
            f'<path d="M{x(low)} {cy} H{x(high)}" stroke="{color}" stroke-width="4" stroke-linecap="round"/><circle cx="{x(p)}" cy="{cy}" r="6" fill="{color}" stroke="white" stroke-width="1.5"/>'
        )
        text(423, cy + 6, f"{p:.1%}", 17, True, color, "end")
    text(15, 301, "Measured twice", 16, True)
    s.append('<path d="M15 359 H425" stroke="#c3d7d6"/>')
    text(15, 383, "Guessing gets 50% right.", 17, True)
    text(15, 405, "Lines show the 95% range when we sample")
    text(15, 425, "whole drug families again.")
    return ("\n".join(s) + "\n</svg>\n").encode()


def run(check):
    out = svg(*results())
    if check:
        if OUT.read_bytes() != out:
            raise ValueError("Stale comparison")
    else:
        OUT.write_bytes(out)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    run(p.parse_args().check)

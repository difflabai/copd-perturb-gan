"""Display the COPD drug matches with full paired uncertainty."""

import argparse
from html import escape
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE / "immune"
CHART = HERE.parents[2] / "docs/immune-match.svg"


def render():
    raw = pd.read_csv(ROOT / "trial.csv")
    p = raw[(raw.tissue == "Sputum") & (raw["group"] == "other")].set_index(
        ["panel", "rule", "test", "subset"], verify_integrity=True
    )
    h = pd.read_csv(ROOT / "summary.csv")
    counts = h[(h["group"] == "other") & (h.drug == "mac")].set_index(
        "rule", verify_integrity=True
    )
    score = counts.loc["ParticleGAN"]
    if score.identified != score.donors or score.donors != 6:
        raise ValueError("Different outcome")
    ink = "#143040"
    note = "#415868"
    signal = "#006863"
    gray = "#cad7dc"
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 656 560" role="img" aria-labelledby="title desc">',
        '<title id="title">Does the immune cell prediction match COPD sputum?</title>',
        '<desc id="desc">All six donors showed the expected drug response in the lab. In 24 people with COPD, every interval in this plot crosses zero. The score changes sign after adjusting for the chip.</desc>',
        '<rect width="656" height="560" rx="18" fill="#f6f9f8"/>',
        '<g font-family="Arial, sans-serif">',
    ]

    def text(x, y, t, k=21, c=ink, b=400, align="start"):
        out.append(
            f'<text x="{x}" y="{y}" font-size="{k}" font-weight="{b}" text-anchor="{align}" fill="{c}">{escape(str(t))}</text>'
        )

    def line(x, y, w, h, color=gray, k=2):
        out.append(
            f'<path d="M{x:.1f} {y} L{w:.1f} {h}" stroke="{color}" stroke-width="{k}" stroke-linecap="round" fill="none"/>'
        )

    def loc(v):
        return 370 + 1220 * v

    text(22, 39, "Did we recognize azithromycin?", 31, ink, 700)
    text(22, 79, "In immune cells from a new donor", 23, ink, 600)
    for i in range(int(score.donors)):
        out.append(
            f'<rect x="{22 + i * 41}" y="99" width="34" height="26" rx="4" fill="{signal}"/>'
        )
    text(
        287,
        121,
        f"{int(score.identified)} of {int(score.donors)} correct in the lab",
        23,
        signal,
        700,
    )
    line(22, 150, 634, 150)
    text(22, 190, "In sputum from 24 people with COPD", 24, ink, 600)
    for x in [-0.1, 0, 0.1]:
        line(loc(x), 217, loc(x), 414, "#687f89" if not x else gray)
        text(
            loc(x),
            444,
            "0" if not x else f"{x:+.1f}".replace("-", "−"),
            20,
            note,
            400,
            "middle",
        )
    for j, (title, key, subset) in enumerate(
        [
            ("Drug match", "match", "everyone"),
            ("After chip check", "match", "chip"),
            ("Lead over steroid", "vs steroid", "everyone"),
            ("Gain over airway", "vs airway", "everyone"),
        ]
    ):
        row = p.loc[("intersection", "ParticleGAN", key, subset)]
        if (
            row.features != 16615
            or row.treated + row.control != 24
            or row.low >= 0
            or row.high <= 0
        ):
            raise ValueError("Different trial conclusion")
        y = 238 + 52 * j
        text(22, y + 7, title, 21, ink, 500)
        color = "#265674"
        line(loc(row.low), y, loc(row.high), y, color, 5)
        out.append(
            f'<circle cx="{loc(row.score):.1f}" cy="{y}" r="9" fill="{color}" stroke="#fff" stroke-width="2"/>'
        )
        text(634, y + 8, f"{row.score:+.3f}".replace("-", "−"), 22, ink, 700, "end")
    text(22, 498, "Every 95% interval includes zero. We can’t reliably", 22, note)
    text(22, 530, "distinguish the drug in people from this test.", 22, note)
    return "\n".join([*out, "</g>", "</svg>", ""])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    if p.parse_args().check:
        if CHART.read_text() != render():
            raise ValueError(CHART)
    else:
        CHART.write_text(render())

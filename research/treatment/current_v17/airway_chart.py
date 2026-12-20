"""Show where each model agreed with a separate clinical RNA result."""

import argparse
from html import escape

import airway_data as a
import airway_direction as d

PATH = a.ROOT.parents[1] / "docs" / "airway-trials.svg"
GROUPS = [
    ("Sputum", "New test · azithromycin", "24 people · sputum"),
    ("FOR/BUD", "Budesonide added to formoterol", "36 people · airway brushes"),
    ("fluticasone_6mo", "Fluticasone vs placebo", "53 people · airway biopsies"),
]
COLORS = ["#006960", "#454c75"]
RULES = [d.PG, d.RAW]


def render():
    df = a.read("treatment.csv.gz")
    df = df[
        (df.smoking == "both")
        & (df.panel.astype(str) == a.PANEL)
        & (df["size"] == "all")
        & df.subset.ne("chip")
    ]
    w = 664
    h = 577
    dark = "#132d3b"
    mid = "#405463"
    svg = [
        f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="t desc">',
        '<title id="t">Can the model recognize a change in treated airways?</title>',
        '<desc id="desc">Neither method detected a clear shift with azithromycin. Both picked up a shift with the inhalers. The lines show intervals from resampling people.</desc>',
        f'<rect width="{w}" height="{h}" fill="#fafcfb" rx="14"/>',
        '<g font-family="Arial, Helvetica, sans-serif">',
    ]

    def text(x, y, v, size=20, color=dark, weight=400, anchor="start"):
        svg.append(
            f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{weight}">{escape(v)}</text>'
        )

    def line(x, y, x1, y1, color, width=2):
        svg.append(
            f'<path d="M{x:.2f} {y} L{x1:.2f} {y1}" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>'
        )

    def xx(score):
        if not -0.3 < score < 0.56:
            raise ValueError("Update limits")
        return 322 + score * 485

    text(22, 34, "Did gene activity move toward the group", 26, weight=700)
    text(22, 65, "without COPD?", 26, weight=700)
    text(22, 97, "Less like that group", 19, mid)
    text(640, 97, "More like that group", 19, mid, 400, "end")
    text(322, 97, "0", 19, dark, 600, "middle")
    line(20, 110, 640, 110, "#b1c1c5")
    for n, (key, title, sub) in enumerate(GROUPS):
        y = 137 + 126 * n
        text(22, y, title, 22, dark, 700)
        text(22, y + 23, sub, 19, mid)
        line(322, y + 33, 322, y + 92, "#79939c")
        for j, (rule, color) in enumerate(zip(RULES, COLORS, strict=True)):
            pos = y + 50 + j * 32
            s = df[(df.key == key) & (df.method == rule)]
            if len(s) != 1:
                raise ValueError("Missing trial")
            v = s.iloc[0]
            text(22, pos + 7, "Average" if j else d.PG, 20, color, 600)
            line(xx(v.low), pos, xx(v.high), pos, color, 4)
            for i in [v.low, v.high]:
                line(xx(i), pos - 6, xx(i), pos + 6, color, 2)
            svg.append(
                f'<circle cx="{xx(v.score):.2f}" cy="{pos}" r="8" fill="{color}" stroke="#fff" stroke-width="2"/>'
            )
            text(
                642, pos + 7, f"{v.score:+.2f}".replace("-", "−"), 21, color, 700, "end"
            )
        line(20, y + 105, 640, y + 105, "#d5e1e3", 1)
    text(22, 524, "Lines show 95% intervals from resampling people.", 20, mid)
    text(22, 554, "The studies measured RNA. Breathing is a separate test.", 20, mid)
    return "\n".join([*svg, "</g>", "</svg>", ""])


def run(check):
    new = render()
    if check:
        if PATH.read_text() != new:
            raise ValueError("Stale figure")
    else:
        PATH.write_text(new)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    run(p.parse_args().check)

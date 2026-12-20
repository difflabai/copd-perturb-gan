"""Show what the training correction changed in the two different airway tests."""

import argparse
from html import escape

from cilia_fit import a, read

PATH = a.ROOT.parents[1] / "docs" / "airway-training.svg"
METHODS = [
    ("pg3000", "Earlier fit"),
    ("mixed17", "Fixed · v17"),
    ("mixed21", "Fixed · v21"),
    ("direct", "Average"),
    ("lower", "Pick lower"),
]
COLORS = ["#706680", "#156e6b", "#005e59", "#3b517e", "#3b517e"]


def numbers():
    raw = read("summary.csv")
    z = raw[
        (raw["limit"] == 12) & (raw.study == "differentiation") & (raw.subset == "all")
    ].set_index("method", verify_integrity=True)
    choices = read("choices.csv.gz")
    df = choices[(choices["limit"] == 12) & (choices.check == "full")]
    if df.duplicated(["rule", "drug"]).any() or not df.registered.eq("unknown").all():
        raise ValueError("Check measurement definition")
    good = df.low_fraction.gt(df.high_fraction) == df.selected_low
    vals = good.groupby(df.rule).agg(["size", "sum"])
    if not vals["size"].eq(4).all() or not z.n.eq(12).all():
        raise ValueError("Incomplete evidence")
    return [
        (
            label,
            None if k == "lower" else int(z.at[k, "positive"]),
            int(vals.at[k, "sum"]),
        )
        for k, label in METHODS
    ]


def render():
    dark = "#182c40"
    ink = "#435366"
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 636 525" width="636" height="525" role="img" aria-labelledby="title desc">',
        '<title id="title">The fixed model caught the cell change, then missed a concentration choice</title>',
        '<desc id="desc">The earlier fit matched four of twelve donor directions. Both fixed models matched twelve. With the same CellGemma inputs, they chose three of four higher ciliated fractions. Choosing the lower concentration gave all four.</desc>',
        '<rect width="636" height="525" rx="12" fill="#fafcfb"/>',
        '<g font-family="Arial, Helvetica, sans-serif">',
    ]

    def text(x, y, v, size=22, color=dark, bold=400, anchor="start"):
        svg.append(
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{bold}" fill="{color}" text-anchor="{anchor}">{escape(v)}</text>'
        )

    def track(pos, y, n, total, step, color):
        for k in range(total):
            fill = color if k < n else "#dce4e9"
            svg.append(
                f'<rect x="{pos + k * step}" y="{y - 17}" height="21" rx="3" width="{step - 3}" fill="{fill}"/>'
            )
        text(pos + total * step + 9, y + 2, str(n), 22, color, 700)

    text(21, 36, "Does a better model pick a better test?", 27, dark, 700)
    text(21, 72, "Left", 21, ink, 700)
    text(77, 72, "Did cells mature in the predicted direction?", 21, ink)
    text(21, 101, "Right", 21, ink, 700)
    text(87, 101, "Which amount gave a higher ciliated fraction?", 21, ink)
    text(23, 154, "Method", 21, ink, 700)
    text(185, 154, "Donors · 12", 21, ink, 700)
    text(430, 154, "Drug pairs · 4", 21, ink, 700)
    for j, ((label, n, hit), color) in enumerate(zip(numbers(), COLORS, strict=True)):
        y = 193 + 52 * j
        svg.append(f'<path d="M21 {y - 26}H614" stroke="#d0dee4"/>')
        text(23, y, label, 22, color, 700 if j == 2 else 400)
        if n is not None:
            track(185, y, n, 12, 15, color)
        else:
            text(185, y, "No model used", 20, ink)
        track(431, y, hit, 4, 33, color)
    svg.append('<path d="M21 429H614" stroke="#d0dee4"/>')
    text(22, 460, "All four higher amounts disrupted the cell layer.", 21, dark, 700)
    text(22, 492, "A higher fraction needn’t mean better mucus clearance.", 21, ink)
    return "\n".join([*svg, "</g>", "</svg>", ""])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    if p.parse_args().check:
        if PATH.read_text() != render():
            raise ValueError("Changed figure")
    else:
        PATH.write_text(render())

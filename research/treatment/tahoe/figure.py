"""A compact two-level comparison for the six previously unresolved medicines."""

import argparse
import csv
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
INK = "#142b42"
TEXT = "#3d556e"


def label(x, y, s, size=18, color=INK, bold=False, anchor="start"):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" text-anchor="{anchor}" font-weight="{700 if bold else 400}">{escape(str(s))}</text>'


def chart():
    with (HERE / "results.csv").open(newline="") as f:
        rows = sorted(
            [
                r
                for r in csv.DictReader(f)
                if r["primary"] == "1" and r["lab"] == "Too little data"
            ],
            key=lambda r: r["name"],
        )
    assert len(rows) == 6 and all(r["direct"] == r["separate"] == "0" for r in rows)
    desc = " ".join(
        r["name"].capitalize()
        + " moved in the intended direction at "
        + (
            "the lower level only."
            if float(r["low_direct_min"]) > 0
            else "the higher level only."
            if float(r["high_direct_min"]) > 0
            else "neither level."
        )
        for r in rows
    )
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="432" height="409" viewBox="0 0 432 409" font-family="Arial, Liberation Sans, sans-serif" role="img" aria-labelledby="title desc">',
        '<title id="title">None of the six showed the intended gene change at both levels.</title>',
        f'<desc id="desc">{escape(desc)}</desc>',
        '<rect width="432" height="409" fill="#fff" rx="14"/>',
        label(18, 32, "Did the genes move the right way?", 23, INK, True),
        label(18, 59, "Six medicines tested in lung cancer cells", 18, TEXT),
        label(18, 99, "Medicine", 18, TEXT, True),
        label(244, 99, "Lower", 18, TEXT, True, "middle"),
        label(361, 99, "Higher", 18, TEXT, True, "middle"),
    ]
    for i, r in enumerate(rows):
        y = 111 + 42 * i
        out.extend(
            [
                f'<path d="M18 {y}H414" stroke="#d5e0e9"/>',
                label(18, y + 28, r["name"].capitalize(), 19, INK, True),
            ]
        )
        for col, x in [("low", 244), ("high", 361)]:
            pos = float(r[col + "_direct_min"]) > 0
            color, bg = ("#065750", "#c7f2e5") if pos else ("#733609", "#fae9d9")
            out.extend(
                [
                    f'<rect x="{x - 48}" y="{y + 5}" width="96" height="32" rx="6" fill="{bg}"/>',
                    label(x, y + 28, "Yes" if pos else "No", 19, color, True, "middle"),
                ]
            )
    out.append(
        label(18, 390, "A gene change cannot tell us who breathes better.", 17, TEXT)
    )
    return "\n".join(out + ["</svg>"]) + "\n"


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--check", action="store_true")
    path = HERE / "six.svg"
    if args.parse_args().check:
        assert chart() == path.read_text()
    else:
        path.write_text(chart())

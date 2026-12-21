"""Compare two prespecified assessments with a separate post hoc check."""

import csv
from pathlib import Path

from .comparators_chart import GRAY, TEAL, Canvas

ROOT = Path(__file__).parent / "outside"
TITLE = "Two inhalers compared directly"
HEIGHT = 594


def table():
    with (ROOT / "other_forecasts.csv").open(encoding="utf8", newline="") as f:
        items = {(r["trial"], r["origin"]): r for r in csv.DictReader(f)}
    out = []
    for trial, origin, tag in [
        ("NCT01709903", "primary", "LANTERN · 26 weeks"),
        ("NCT01782326", "primary", "FLAME · 52 weeks"),
        (
            "NCT01315249",
            "published trough with posted arm scores",
            "Extra check · ILLUMINATE · 26 weeks",
        ),
    ]:
        r = items[trial, origin]
        if r["key"] != "indacaterol/glycopyrronium vs fluticasone/salmeterol":
            raise ValueError("Check inhalers")
        out.append((tag, *[f"{float(r[k]):.2f}" for k in ("smooth_3000", "y")]))
    if [row[1:] for row in out] != [
        ("0.83", "0.80"),
        ("0.73", "1.20"),
        ("1.21", "1.23"),
    ]:
        raise ValueError("Check report")
    return out


def render():
    t = table()
    c = Canvas(
        HEIGHT,
        TITLE,
        "Indacaterol with glycopyrronium versus salmeterol with fluticasone. Lung health advantage in points. "
        + " ".join(f"{a}, ParticleGAN {b}, patient reports {v}." for a, b, v in t),
    )
    c.text(20, 35, "Two inhalers compared directly", 23, 700, TEAL)
    c.text(20, 73, "Small gains in all three trials", 26, 700)
    c.text(20, 108, "Average advantage on a 100-point survey", 20, 400, GRAY)
    for i, (label, one, two) in enumerate(t):
        y = 155 + 136 * i
        c.text(20, y, label, 21, 700)
        for j, (name, val, color) in enumerate(
            [("ParticleGAN", one, TEAL), ("Reported", two, GRAY)]
        ):
            h = y + 39 * j + 38
            c.text(20, h, name, 19, 700, color)
            c.parts.append(
                f'<rect x="145" y="{h - 14}" width="285" height="14" rx="5" fill="#dbe5e9"/>'
            )
            c.parts.append(
                f'<rect x="145" y="{h - 14}" width="{float(val) * 190:.2f}" height="14" rx="5" fill="{color}"/>'
            )
            c.text(491, h, val, 21, 700, color, True)
        c.rule(y + 99)
    c.text(20, 567, "The extra check is separate from the 21 trials.", 19)
    return c.finish()

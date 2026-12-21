"""Show how missing links affect the 24-week budesonide comparison."""

import csv
from pathlib import Path

from .comparators_chart import GRAY, INK, OCHRE, TEAL, Canvas

P = Path(__file__).parent / "inhaler_benefit"


def read():
    with (P / "ranges.csv").open(encoding="utf8", newline="") as f:
        entries = [
            v
            for v in csv.DictReader(f)
            if v["first"] == "BGF320"
            and v["second"] == "GFF"
            and v["event"] == "confirmed"
            and v["unmeasured"] == "False"
        ]
    vals = {
        (v["grade"], v["switches"]): [
            float(v[term]) for term in ["low", "high", "outer_low", "outer_high"]
        ]
        for v in entries
    }
    if len(entries) != 4 or len(vals) != 4:
        raise ValueError("Different scenarios")
    return vals


def render():
    q = read()
    title = "How much could pneumonia change the result?"
    alt = "Difference in recorded responders without confirmed pneumonia per 100 at week 24. With the same groups it ranges from 5.8 to 9.2. Allowing changes gives 0.7 to 15.1. Including responses after stopping gives minus 0.9 to 13.5. The last two uncertainty ranges include zero."
    c = Canvas(475, title, alt)
    c.text(20, 32, "COPD   /   Budesonide added to two inhalers", 20, 700, TEAL)
    c.text(20, 74, "More people improved without", 26, 700)
    c.text(20, 105, "a pneumonia record?", 26, 700)
    c.text(20, 141, "Difference per 100 at 24 weeks", 21, 400, GRAY)

    def x(v):
        return round(31 + (v + 6) * 18.28, 2)

    def num(v):
        return f"{v:+.1f}".replace("-", "−")

    for v in (0, 5):
        c.parts.append(
            f'<path d="M{x(v)} 192V410" stroke="#99aebb" stroke-width="1.8" stroke-dasharray="5 4"/>'
        )
    for v in [-5, 0, 5, 10, 15, 20]:
        c.text(x(v), 182, str(v).replace("-", "−"), 18, 700, INK, True)
    for i, (k, label) in enumerate(
        [
            (("responders", "none"), "If groups stayed the same"),
            (("responders", "unrestricted"), "Allow group changes"),
            (("policy", "unrestricted"), "Also count after stopping"),
        ]
    ):
        y = 240 + 76 * i
        a, b, l, h = q[k]
        col = TEAL if l > 0 else OCHRE
        c.text(20, y - 24, label, 20, 600)
        c.text(358, y - 24, num(a) + " to " + num(b), 20, 700, col)
        c.parts.append(
            f'<path d="M{x(l)} {y} H{x(h)} M{x(l)} {y - 6}v12 M{x(h)} {y - 6}v12" stroke="#516778" stroke-width="2.5"/>'
        )
        c.parts.append(
            f'<rect x="{x(a)}" y="{y - 7}" width="{x(b) - x(a):.2f}" height="14" rx="3" fill="{col}"/>'
        )
    c.rule(416)
    c.text(20, 442, "Thick bars allow for missing patient links.", 19, 400, GRAY)
    c.text(20, 465, "Thin lines add sampling uncertainty (95%).", 19, 400, GRAY)
    return c.finish()

"""Matched day-85 responses at the available nebulized strength."""

import csv
from pathlib import Path

from .comparators_chart import GRAY, INK, OCHRE, TEAL, Canvas

P = Path(__file__).parent / "revefenacin"


def rows(file):
    with (P / (file + ".csv")).open(encoding="utf8", newline="") as f:
        return [
            v
            for v in csv.DictReader(f)
            if v["against"] == "placebo" and v["outcome"] == "assessed"
        ]


def render():
    q = {r["study"]: r for r in rows("differences")}
    (s,) = [
        r
        for r in rows("summaries")
        if r["weight"] == "starters" and r["subset"] == "all"
    ]
    if len(q) != 3 or sum(int(r["n"]) + int(r["m"]) for r in q.values()) != int(
        s["assessed"]
    ):
        raise ValueError("Changed study set")
    title = "Revefenacin at 175 micrograms versus placebo"
    alt = "More people reported an improvement in breathing-related health at day 85 in all three trials. Per 100 assessed, 15 more improved in 0126, 6 in 0127, and 13 in China. Two individual intervals include zero. 284 of 1,070 results are missing."
    c = Canvas(500, title, alt)
    c.text(20, 32, "COPD   /   Revefenacin compared with placebo", 20, 700, TEAL)
    c.text(20, 75, "How many more felt better?", 28, 700)
    c.text(20, 109, "Extra responders per 100 assessed on day 85", 21, 400, GRAY)

    def x(v):
        return round(38 + (v + 10) * 11.73, 2)

    c.parts.append(
        f'<path d="M{x(0)} 155V410" stroke="#7995a4" stroke-width="2" stroke-dasharray="5 4"/>'
    )
    for v in [-10, 0, 10, 20, 30]:
        c.text(x(v), 144, str(v).replace("-", "−"), 18, 700, INK, True)
    for i, (r, label) in enumerate(
        [
            (q["0126"], "Trial 0126"),
            (q["0127"], "Trial 0127"),
            (q["REV-3001"], "China"),
            (s, "Combined"),
        ]
    ):
        y = 200 + 65 * i
        a, l, h = [
            float(r[term])
            for term in ("estimate" if i == 3 else "difference", "low", "high")
        ]
        col = TEAL if l > 0 else OCHRE
        n = int(s["assessed"]) if i == 3 else int(r["n"]) + int(r["m"])
        if i == 3:
            c.rule(y - 47)
        c.text(20, y - 20, label, 21, 700)
        c.text(195, y - 20, f"{n} people", 19, 400, GRAY)
        c.text(388, y - 20, f"{a:+.1f} in 100", 20, 700, col)
        c.parts.append(
            f'<path d="M{x(l)} {y} H{x(h)} M{x(l)} {y - 6}v12 M{x(h)} {y - 6}v12" stroke="#516778" stroke-width="3.0"/>'
        )
        c.parts.append(
            f'<circle cx="{x(a)}" cy="{y}" r="{9 if i == 3 else 7}" fill="{col}"/>'
        )
    c.rule(422)
    c.text(20, 449, "Lines show approximate 95% intervals.", 19, 400, GRAY)
    c.text(
        20,
        478,
        f"{int(s['missing'])} of {int(s['started']):,} people lack a response result.",
        20,
        700,
    )
    return c.finish()

"""Build the patient comparison from the archived counts, without a plotting dependency."""

import csv
from math import log2
from pathlib import Path

from .comparators_chart import GRAY, INK, TEAL, Canvas

HERE = Path(__file__).parent


def table(path):
    with (HERE / path).open(newline="", encoding="utf8") as f:
        return list(csv.DictReader(f))


def one(rows, **keys):
    found = [r for r in rows if all(r[k] == v for k, v in keys.items())]
    if len(found) != 1:
        raise ValueError("Check the trial panel")
    return found[0]


def interval(c, x, y, r, color):
    low, point, high = (x(float(r[k])) for k in ("low", "estimate", "high"))
    if not 22 <= low <= point <= high <= 520:
        raise ValueError("Check interval scale")
    c.parts.append(
        f'<path d="M{low:.1f},{y} H{high:.1f} M{low:.1f},{y - 6}v12 M{high:.1f},{y - 6}v12" stroke="{color}" stroke-width="3" fill="none"/>'
    )
    c.parts.append(
        f'<circle cx="{point:.1f}" cy="{y}" r="7" fill="{color}" stroke="white" stroke-width="1.5"/>'
    )


def render():
    base = table("additional/associations.csv")
    term = "Chronic obstructive pulmonary disease"
    choices = [
        ("canagliflozin", "Canagliflozin"),
        ("sglt", "All SGLT drugs"),
        ("empagliflozin", "Empagliflozin"),
    ]
    rows = [
        one(base, name=k, stage=s, term=term)
        for k, _ in choices
        for s in ["first", "additional"]
    ]
    if not (
        all(float(r["estimate"]) < 1 for r in rows)
        and all(float(r["high"]) > 1 for r in rows[1::2])
    ):
        raise ValueError("Revisit interpretation")
    title = "Did the early signal hold up?"
    alt = (
        "Serious reports coded COPD, drug versus placebo. Odds ratios and 95% intervals. "
        + " ".join(
            f"{r['name']} {r['stage']} {float(r['estimate']):.2f} ({float(r['low']):.2f} to {float(r['high']):.2f})."
            for r in rows
        )
        + " All three follow-ups allow no difference."
    )
    c = Canvas(550, title, alt)
    c.text(20, 34, "COPD   /   Diabetes medicines", 19, 700, TEAL)
    c.text(20, 76, title, 26, 700)
    c.text(20, 107, "Serious reports coded COPD vs placebo", 20, 400, GRAY)

    def x(a):
        return 405 + 70 * log2(a)

    c.text(20, 146, "Odds ratio", 17, 600, GRAY)
    c.text(229, 146, "Fewer", 17, 600, TEAL)
    c.text(405, 146, "Equal", 17, 600, INK, True)
    c.text(486, 146, "More", 17, 600, GRAY, True)
    c.parts.append(
        '<path d="M405 155 V432" stroke="#6a7b83" stroke-width="1.5" stroke-dasharray="5,4"/>'
    )
    for i, (_, label) in enumerate(choices):
        y = 173 + 92 * i
        c.text(20, y, label, 20, 700)
        for j, sub in enumerate(["First", "New trials"]):
            r = rows[i * 2 + j]
            col = TEAL if j else GRAY
            base = y + 27 + j * 27
            c.text(20, base, sub, 18, 700 if j else 400, col)
            c.text(144, base, f"{float(r['estimate']):.2f}", 18, 700, col)
            interval(c, x, base - 6, r, col)
    for a in [0.25, 0.5, 1, 2]:
        c.text(x(a), 453, str(a), 16, 500, GRAY, True)
    c.rule(468)
    c.text(20, 499, "Every new interval includes equal odds.", 22, 700)
    c.text(20, 528, "Lines show 95% intervals. Breathing was untested.", 18, 400, GRAY)
    return c.finish()

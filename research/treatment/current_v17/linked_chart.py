"""Render a trial comparison from forecasts saved before grading."""

import csv
from pathlib import Path

from .comparators_chart import GRAY, OCHRE, TEAL, Canvas

ROOT = Path(__file__).parent / "linked"


def rows(name):
    with (ROOT / (name + ".csv")).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def marker(c, x, y, value, kind):
    color = (GRAY, OCHRE, TEAL)[kind]
    shape = (
        f'<rect x="{x - 6:.1f}" y="{y - 6}" height="12" width="12" rx="2" fill="{color}"/>'
        if kind == 0
        else f'<path d="M{x:.1f},{y - 8}l8,8 -8,8 -8,-8z" fill="{color}"/>'
        if kind == 1
        else f'<circle cx="{x:.1f}" cy="{y}" r="7" fill="{color}"/>'
    )
    c.parts.append(shape)
    if value:
        c.text(473, y + 6, value, 18, 700, color, True)


def render():
    def number(x):
        return f"{x:+.2f}".replace("-", "−")

    trials = [
        ("NCT01437397", "AUGMENT"),
        ("NCT01462942", "ACLIFORM"),
        ("NCT03022097", "NCT03022097"),
    ]
    data = []
    for trial, label in trials:
        (row,) = [r for r in rows("dist_predictions") if r["trial"] == trial]
        if row["drug"] != "aclidinium" or not 100 < float(row["x"]) < 135:
            raise ValueError("Check comparison")
        data.append(
            (label, round(float(row["x"])), float(row["smooth_3000"]), float(row["y"]))
        )
    title = "More air, different answers"
    desc = "Aclidinium compared with placebo at 24 weeks. " + " ".join(
        f"{name}, airflow rose by {x} mL. The model predicted {number(model)} points on the breathing questionnaire and the trial showed {number(actual)}."
        for name, x, model, actual in data
    )
    c = Canvas(547, title, desc)
    c.text(22, 39, title, 26, 700)
    c.text(22, 70, "Aclidinium vs placebo after 24 weeks", 20)
    c.text(22, 102, "How much easier did daily life feel?", 20, 700)
    c.text(22, 129, "More points mean better breathing-related health.", 18, 400, GRAY)
    for i, (name, x, model, actual) in enumerate(data):
        y = 171 + 110 * i
        c.text(22, y, name, 19, 700)
        c.text(254, y, f"Airflow  +{x} mL", 18, 700, GRAY)
        c.parts.append(
            f'<path d="M210 {y + 14}v55" stroke="#8da4ad" stroke-width="2" stroke-dasharray="3 3"/>'
        )
        for j, (label, value) in enumerate(
            [("Our model", model), ("Trial result", actual)]
        ):
            top = y + 28 + 30 * j
            pos = 210 + 47 * value
            if not 149 < pos < 427:
                raise ValueError("Revisit axis")
            c.text(22, top + 6, label, 18, 700 if j else 400)
            c.parts.append(
                f'<path d="M150 {top}H426" stroke="#dce7eb" stroke-width="3"/><path d="M210 {top}H{pos:.1f}" stroke="{TEAL if j else GRAY}" stroke-width="3"/>'
            )
            marker(c, pos, top, number(value), j * 2)
        c.rule(y + 83)
    c.text(22, 505, "ParticleGAN predicted about two points each time.", 18, 700)
    c.text(
        22, 530, "Trial averages vary. The dotted line marks no change.", 17, 400, GRAY
    )
    return c.finish()

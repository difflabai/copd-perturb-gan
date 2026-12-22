"""Compare one-year response, pneumonia and serious pneumonia on the same scale."""

import csv
import hashlib
import json
import math
from pathlib import Path

from .comparators_chart import GRAY, OCHRE, TEAL, Canvas

HERE = Path(__file__).resolve().parent


P = HERE / "ethos_year"
SOURCE = "current_v17/ethos_year/rates.csv"
TITLE = "Adding budesonide for one year"
SUBTITLE = "Both groups took the same two other drugs."
COLUMNS = ("Outcome", "With budesonide", "Two drugs alone")
HEIGHT = 480
ORDER = {
    "response": "Breathing and daily life improved",
    "confirmed": "Confirmed pneumonia",
    "serious": "Serious confirmed pneumonia",
}


def data():
    path = P / "rates.csv"
    if (
        hashlib.sha256(path.read_bytes()).hexdigest()
        != json.loads((P / "sources.json").read_text())["output"]["rates"]
    ):
        raise ValueError("Changed ETHOS rates")
    with path.open(newline="") as f:
        return [
            r
            for r in csv.DictReader(f)
            if r["week"] == "52" and r["triple"] == "BGF320"
        ]


def results(raw):
    if [r["outcome"] for r in raw] != list(ORDER):
        raise ValueError("Expected all three one-year outcomes")
    for r in raw:
        if (r["triple"], r["week"]) != ("BGF320", "52"):
            raise ValueError("Only the higher strength at week 52")
        percents = []
        for side in ("with", "without"):
            x, n = int(r[side + "_count"]), int(r[side + "_total"])
            v = 100 * x / n
            if not 0 <= v <= 50 or not math.isclose(v, float(r[side + "_pct"])):
                raise ValueError("Changed percentage or scale")
            percents.append(v)
        yield ORDER[r["outcome"]], percents


def rows():
    return [
        (label, *(f"{x:.1f}%" for x in values)) for label, values in results(data())
    ]


def render():
    note = "Serious cases are included in confirmed cases."
    desc = (
        SUBTITLE
        + " "
        + " ".join(
            f"{k}. With budesonide {a}, two drugs alone {b}." for k, a, b in rows()
        )
        + " "
        + note
    )
    c = Canvas(HEIGHT, TITLE, desc)
    c.text(20, 36, TITLE, 29, 700)
    c.text(20, 67, SUBTITLE, 22, 400, GRAY)
    for i, (label, values) in enumerate(results(data())):
        y = 113 + i * 119
        c.rule(y - 30)
        c.text(20, y, label, 23, 700)
        for j, v in enumerate(values):
            yy = y + 32 + 32 * j
            color = GRAY if j else TEAL if i == 0 else OCHRE
            c.text(20, yy, COLUMNS[1 + j], 20, 700 if not j else 400, color)
            c.parts.extend(
                [
                    f'<rect x="208" y="{yy - 16}" width="232" height="16" fill="#e1e9ed" rx="2"/>',
                    f'<rect x="208" y="{yy - 16}" width="{232 * v / 50:.3f}" height="16" rx="2" fill="{color}"/>',
                ]
            )
            c.text(454, yy, f"{v:.1f}%", 21, 700, color)
    c.rule(440)
    c.text(20, 466, note, 20, 400, GRAY)
    return c.finish()

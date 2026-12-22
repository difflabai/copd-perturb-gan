"""Check the source table before generating a small figure for the detailed report."""

import csv
import hashlib
import json
from pathlib import Path

from .comparators_chart import GRAY, INK, OCHRE, TEAL, Canvas

HERE = Path(__file__).resolve().parent
P = HERE / "forecast_stability"
TITLE = "The drug score made the estimate worse"


def data():
    src = P / "scores.csv"
    proof = json.loads((P / "evaluation.json").read_text())
    if hashlib.sha256(src.read_bytes()).hexdigest() != proof["tables"]["scores"]:
        raise ValueError("Forecast results changed")
    with src.open(newline="", encoding="utf8") as f:
        return list(csv.DictReader(f))


def results(table):
    for method, name, step in [
        ("molecule", "With each drug’s score", 3000),
        ("center", "Same score for every drug", 3000),
        ("clinical", "Trained without scores", 3000),
        ("origin", "Airflow alone, simple line", 0),
    ]:
        rows = [
            r
            for r in table
            if (r["method"], r["panel"], r["unit"], r["step"])
            == (method, "main", "combined", str(step))
        ]
        if (
            len(rows) != 1
            or rows[0]["drugs"] != "14"
            or rows[0]["complete"] != "14"
            or not 0 <= float(rows[0]["mae"]) <= 2
        ):
            raise ValueError("Unexpected trial count or result")
        yield name, float(rows[0]["mae"])


def render():
    rows = list(results(data()))
    if any(rows[0][1] <= n for _, n in rows[1:]):
        raise ValueError("Revisit conclusion")
    desc = (
        "Average errors in survey points. "
        + ". ".join(f"{k} {v:.2f}" for k, v in rows)
        + ". Lower is better."
    )
    c = Canvas(452, TITLE, desc)
    c.text(22, 33, "COPD   /   14 medicines in 40 comparisons", 19, 700, TEAL)
    c.text(22, 71, "Did the scores help?", 28, 700)
    c.text(22, 101, "Average error in survey points. Lower is better.", 20, 400, GRAY)
    for j, (label, v) in enumerate(rows):
        y = 144 + j * 71
        color = OCHRE if j == 0 else TEAL if j == 1 else GRAY
        c.text(22, y, label, 21, 700, INK)
        c.text(489, y + 22, f"{v:.2f}", 24, 700, color, True)
        c.parts.append(
            f'<rect x="22" y="{y + 12}" width="408" height="18" rx="4" fill="#e1eaee"/><rect x="22" y="{y + 12}" width="{v * 204:.2f}" height="18" rx="4" fill="{color}"/>'
        )
    c.rule(405)
    c.text(22, 434, "First two rows use the same eight starts.", 19, 400, GRAY)
    return c.finish()

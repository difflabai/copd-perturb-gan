"""Plot reported observations only. Preserve denominators and comparison groups."""

import csv
from pathlib import Path

from .comparators_chart import GRAY, OCHRE, TEAL, Canvas

ROOT = Path(__file__).parent / "responders"


def records(name):
    with (ROOT / (name + ".csv")).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def bar(c, x, y, w, color):
    if w > 0:
        c.parts.append(
            f'<rect x="{x:.2f}" y="{y - 15}" width="{w:.2f}" height="16" rx="4" fill="{color}"/>'
        )


TITLE = "How many more people felt better?"
HEIGHT = 543


def table():
    items = {v["trial"]: v for v in records("counts") if v["training_panel"] == "True"}
    out = []
    for number, name in [
        ("03930732", "Dupilumab · BOREAS"),
        ("04456673", "Dupilumab · NOTUS"),
        ("04535986", "Ensifentrine · ENHANCE-1"),
        ("04542057", "Ensifentrine · ENHANCE-2"),
    ]:
        v = items["NCT" + number]
        if (
            "Placebo" not in v["comparison"]
            or v["active"].split()[0] != name.split()[0]
        ):
            raise ValueError("Check comparator")
        out.append((name, v["active_pct"] + "%", v["comparison_pct"] + "%"))
    if [v[1:] for v in out] != [
        ("51.5%", "43.1%"),
        ("51.4%", "46.5%"),
        ("58.2%", "45.9%"),
        ("45.4%", "50.3%"),
    ]:
        raise ValueError("Check chart")
    return out


def render():
    t = table()
    c = Canvas(
        HEIGHT,
        TITLE,
        "More or fewer improving per 100 compared with each trial’s placebo. "
        + " ".join(a + ", drug " + b + ", placebo " + p + "." for a, b, p in t),
    )
    c.text(20, 36, "Better breathing and daily life", 25, 700)
    c.text(20, 70, "Extra people improving per 100", 21, 400, GRAY)
    c.text(20, 98, "compared with placebo in each trial", 21, 400, GRAY)
    c.rule(119)
    x = 274
    for i, (label, a, b) in enumerate(t):
        y = (208, 267, 385, 444)[i]
        if i in (0, 2):
            c.text(
                20,
                y - 49,
                label.split(" · ")[0] + (" · 52 weeks" if i == 0 else " · 24 weeks"),
                22,
                700,
            )
            c.parts.append(
                f'<path d="M{x} {y - 30}v101" stroke="#718392" stroke-width="2"/>'
            )
        name = label.split(" · ")[1]
        c.text(20, y, name, 18, 700, GRAY)
        v = round(float(a[:-1]) - float(b[:-1]), 1)
        w = abs(v) * 13.5
        color = TEAL if v > 0 else OCHRE
        bar(c, x if v > 0 else x - w, y, w, color)
        c.text(487, y, ("+" if v > 0 else "−") + f"{abs(v):.1f}", 21, 700, color, True)
        if i in (1, 3):
            c.rule(y + 29)
    c.text(20, 502, "Different groups of people took part.", 19, 400, GRAY)
    c.text(20, 527, "The trials did not compare the drugs directly.", 19, 400, GRAY)
    return c.finish()

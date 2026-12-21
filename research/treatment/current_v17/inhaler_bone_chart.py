"""Compare model decisions for identical molecules written in equivalent ways."""

import csv
from pathlib import Path

from .comparators_chart import GRAY, TEAL, Canvas

P = Path(__file__).parent
BONE = False
HEIGHT = 498
TITLE = (
    "Which inhaled steroid did our model flag?"
    if BONE
    else "Did the same inhaled steroid always come first?"
)
NAMES = ["Budesonide", "Fluticasone furoate", "Fluticasone propionate"]


def read(k):
    with (P / k).open(newline="", encoding="utf8") as f:
        return list(csv.DictReader(f))


def data():
    r = [
        q
        for q in read("inhaler_text/frequency.csv")
        if q["form"] == "main" and q["field"] == "score"
    ]
    n = [int(q["wins"]) for q in r]
    if (
        [q["drug"].capitalize() for q in r] != NAMES
        or sum(n) != 343
        or {q["orders"] for q in r} != {"343"}
        or any(int(q["ties"]) for q in r)
        or [q["canonical"] for q in r] != ["True", "False", "False"]
    ):
        raise ValueError("Check choices and ties")
    if BONE:
        (a,) = [
            q
            for q in read("inhaler_bone/risks.csv")
            if q["measure"] == "bone fracture"
            and q["left"] == "add-on"
            and q["right"] == "control"
        ]
        if [int(a[k]) for k in ["left_count", "left_n", "right_count", "right_n"]] != [
            46,
            2144,
            44,
            2125,
        ] or not float(a["lower"]) < 0 < float(a["upper"]):
            raise ValueError("Changed fracture comparison")
    else:
        a = [
            q
            for q in read("inhaler_bone/rates.csv")
            if q["primary_choice"] == "True" and q["endpoint"] == "moderate or severe"
        ]
        if len({q["id"] for q in a}) != 3 or any(float(q["upper"]) >= 1 for q in a):
            raise ValueError("Recheck flare-ups")
    return n


def table():
    return [
        (s, f"{n} of 343", f"{100 * n / 343:.1f}%")
        for s, n in zip(NAMES, data(), strict=True)
    ]


def render():
    desc = (
        (
            "Times flagged for bone review"
            if BONE
            else "Times picked for flare-up follow-up"
        )
        + " across 343 descriptions. "
        + " ".join(f"{k}, {n}." for k, n, _ in table())
    )
    c = Canvas(HEIGHT, TITLE, desc)
    c.text(20, 35, "Our bone check" if BONE else "Our lung check", 19, 700, TEAL)
    c.text(20, 72, "Same drugs, different choices", 28, 700)
    c.text(20, 106, "We wrote each molecule seven ways.", 20)
    c.text(20, 134, "The names and amounts stayed the same.", 19, 400, GRAY)
    c.text(
        20,
        174,
        "Times flagged for a bone check"
        if BONE
        else "Times picked for a flare-up study",
        18,
        700,
        GRAY,
    )
    c.text(461, 174, "Out of 343", 17, 700, GRAY, True)
    for i, (name, n) in enumerate(zip(NAMES, data(), strict=True)):
        y = 214 + 62 * i
        color = TEAL if i == 0 else GRAY
        c.text(20, y, name, 19, 700, color)
        c.text(501, y, n, 21, 700, color, True)
        c.parts.append(
            f'<rect x="20" y="{y + 10}" width="500" height="13" rx="6" fill="#dbe5e9"/>'
        )
        c.parts.append(
            f'<rect x="20" y="{y + 10}" width="{n * 500 / 343:.2f}" height="13" rx="6" fill="{color}"/>'
        )
    c.rule(386)
    if BONE:
        c.text(20, 421, "Fractures were about as common", 22, 700, TEAL)
        c.text(20, 452, "In one year, 2.1% with budesonide and", 19)
        c.text(20, 479, "2.1% without it had a fracture in ETHOS.", 19)
    else:
        c.text(20, 421, "All three reduced flare-up rates", 22, 700, TEAL)
        c.text(20, 452, "Each trial tested adding one steroid.", 19)
        c.text(20, 479, "None compared all three with each other.", 19)
    return c.finish()

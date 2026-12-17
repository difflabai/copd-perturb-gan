"""Draw the three decisions from the recorded drug-level outcomes."""

import csv
from collections import Counter
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
INK, MUTED, FAINT = "#162941", "#415770", "#dae4ee"
BROWN, GRAY, GOLD = "#9a4c0d", "#637890", "#ffbe37"
PANELS = [
    ("copd", "COPD", (0, 170, 359)),
    ("osteo", "Osteoporosis", (1, 160, 168)),
    ("alz", "Alzheimer’s", (0, 10, 183)),
]
STATUS = {
    "Depends on the study": "mixed",
    "Fell short": "missed",
    "Too little data": "missing",
}


def label(x, y, value, size=24, fill=INK, bold=False, anchor="start"):
    return (
        f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
        f'font-weight="{700 if bold else 400}" fill="{fill}">{escape(str(value))}</text>'
    )


def rect(x, y, w, h, color, radius=0):
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{color}"/>'
    )


def plot():
    with (HERE / "decisions.csv").open(newline="") as f:
        data = list(csv.DictReader(f))
    if len({row["ID"] for row in data}) != len(data):
        raise ValueError("Duplicate ingredient")
    title = "No drug passed both checks reliably"
    desc = []
    items = [
        rect(0, 0, 800, 844, "#ffffff"),
        rect(0, 0, 800, 179, INK),
        label(35, 45, "DiffLab.ai", 26, GOLD, True),
        label(765, 45, "17 December 2026", 21, "#d7e3f1", False, "end"),
        label(35, 103, title, 40, "white", True),
        label(
            35,
            148,
            f"We checked {len(data)} medicines across three diseases.",
            23,
            "#e2edf7",
        ),
        label(35, 238, "Disease", 25, INK, True),
        label(325, 209, "Depends", 24, "#245dc3", True, "middle"),
        label(325, 238, "on study", 24, "#245dc3", True, "middle"),
        label(497, 238, "Fell short", 24, BROWN, True, "middle"),
        label(675, 209, "Too little", 24, MUTED, True, "middle"),
        label(675, 238, "data", 24, MUTED, True, "middle"),
    ]
    for idx, (prefix, name, recorded) in enumerate(PANELS):
        rows = [r for r in data if r[name + " report"]]
        counts = Counter(STATUS[r[name]] for r in rows)
        results = tuple(counts[k] for k in ("mixed", "missed", "missing"))
        if results != recorded:
            raise ValueError("Check the verdict before publishing new data")
        mixed, missed, missing = results
        desc.append(
            f"{name}. {len(rows)} reviewed. {mixed} depended on the study, {missed} fell short, {missing} lacked data."
        )
        y = 257 + idx * 123
        items.extend(
            [
                rect(35, y, 730, 2, FAINT),
                label(35, y + 44, name, 29, INK, True),
                label(35, y + 76, f"{len(rows)} reviewed", 23, MUTED),
                label(325, y + 64, mixed, 41, "#245dc3", True, "middle"),
                label(497, y + 64, missed, 41, BROWN, True, "middle"),
                label(675, y + 64, missing, 41, MUTED, True, "middle"),
            ]
        )
        tip = 730 * mixed / len(rows)
        split = 730 * missed / len(rows)
        items.extend(
            [
                rect(35, y + 94, tip, 12, "#245dc3"),
                rect(35 + tip, y + 94, split, 12, BROWN),
                rect(35 + tip + split, y + 94, 730 - tip - split, 12, GRAY),
            ]
        )
    items.extend(
        [
            rect(0, 643, 800, 201, "#eef4fa"),
            label(35, 686, "Why does one result depend on the study?", 27, INK, True),
            label(35, 725, "One study put azacitidine in range for osteoporosis.", 24),
            label(35, 755, "Two other tests found much less cell growth.", 24),
            label(
                35,
                795,
                "We checked changes in genes and cell growth in the lab.",
                23,
                MUTED,
            ),
            label(
                35,
                826,
                "These results cannot tell us whether people would benefit.",
                23,
                MUTED,
            ),
        ]
    )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="800" height="844" viewBox="0 0 800 844" role="img" aria-labelledby="title desc" font-family="Arial, Liberation Sans, sans-serif">\n'
        + f'<title id="title">{escape(title)}</title><desc id="desc">{escape(" ".join(desc))}</desc>\n'
        + "\n".join(items)
        + "\n</svg>\n"
    )


if __name__ == "__main__":
    (HERE / "comparison.svg").write_text(plot())

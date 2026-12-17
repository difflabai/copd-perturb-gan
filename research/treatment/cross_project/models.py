"""Compare repeated gene changes, including failed picks. Draw one dot per choice."""

import csv
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
INK = "#162941"
MUTED = "#405972"
BLUE = "#2062aa"
TEAL = "#00685b"
NAMES = ("COPD", "Osteoporosis", "Alzheimer’s")
METHODS = (
    "Regression",
    "CellGemma drug",
    "ParticleGAN for pairs",
    "ParticleGAN for pairs repeat",
)
LABELS = ("Regression", "CellGemma", "ParticleGAN 1", "ParticleGAN 2")


def results():
    with (HERE / "paired-models.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    for disease in NAMES:
        for task in ("10 µM", "Lower"):
            tests = [
                r
                for r in rows
                if r["disease"] == disease
                and r["task"] == task
                and r["method"].removesuffix(" reversed") in METHODS
            ]
            group = {r["method"].removesuffix(" reversed"): r for r in tests}
            if (
                len(tests) != 4
                or set(group) != set(METHODS)
                or len({(r["tested"], r["all_hits"]) for r in tests}) != 1
            ):
                raise ValueError((disease, task))
            if task == "Lower" and disease == NAMES[1]:
                ref = group["CellGemma drug"]
                assert (ref["hit"], ref["warning"], ref["unknown_growth"]) == (
                    "4",
                    "3",
                    "1",
                )
            yield (
                disease,
                task,
                int(tests[0]["tested"]),
                int(tests[0]["all_hits"]),
                [int(group[m]["hit"]) for m in METHODS],
            )


def plot():
    items = []

    def text(x, y, value, size=20, weight=450, color=INK, align="start"):
        items.append(
            f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{align}" font-weight="{weight}" fill="{color}">{escape(str(value))}</text>'
        )

    def rect(x, y, w, h, c, r=0):
        items.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" rx="{r}"/>'
        )

    rect(0, 0, 1160, 709, "white")
    text(38, 42, "DiffLab.ai    /    EXISTING MEDICINES", 18, 700, TEAL)
    text(1122, 42, "17 DECEMBER 2026", 17, 600, MUTED, "end")
    title = "Which models found repeat gene changes?"
    text(38, 95, title, 40, 700)
    text(
        38,
        134,
        "Each row compares ten picks per model. A filled dot means the gene change held up on other plates.",
        21,
        450,
        MUTED,
    )
    text(38, 190, "Study and level", 19, 700)
    text(276, 190, "Drugs", 18, 700, INK, "middle")
    for j, label in enumerate(LABELS):
        text(334 + 201 * j, 190, label, 19, 700, TEAL if j < 2 else BLUE)
    desc = []
    for i, (name, task, n, all_hits, values) in enumerate(results()):
        y = 231 + 54 * i
        rect(22, y - 27, 1116, 52, "#f1f6fa" if i % 2 == 0 else "#ffffff", 9)
        text(38, y + 6, name, 19, 700)
        text(183, y + 6, task, 17, 450, MUTED)
        text(276, y + 6, n, 19, 500, MUTED, "middle")
        for j, v in enumerate(values):
            x = 334 + 201 * j
            color = TEAL if j < 2 else BLUE
            text(x, y + 8, v, 25, 700, color)
            for rank in range(10):
                fill = color if rank < v else "#fff"
                border = color if rank < v else "#8196aa"
                items.append(
                    f'<circle cx="{x + 36 + 15 * rank}" cy="{y}" r="5.35" stroke="{border}" fill="{fill}" stroke-width="1.5"/>'
                )
        desc.append(
            f"{name}, {task}, {n} medicines, {all_hits} signals. "
            + ", ".join(f"{method} {v}" for method, v in zip(LABELS, values))
            + "."
        )
    rect(22, 548, 1116, 140, INK, 12)
    text(
        43,
        586,
        "All four lower-level bone signals were in CellGemma’s ten picks.",
        25,
        700,
        "white",
    )
    text(
        43,
        624,
        "Three came with low cell growth. The fourth had no growth measurement. None establishes benefit.",
        20,
        430,
        "#e5eff7",
    )
    text(
        43,
        660,
        "Levels can exceed those in blood. Both COPD runs at 10 µM needed a retry in reverse training order.",
        19,
        450,
        "#e5eff7",
    )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="709" viewBox="0 0 1160 709" role="img" aria-labelledby="title desc" font-family="Arial,Liberation Sans,sans-serif">\n'
        + f'<title id="title">{escape(title)}</title><desc id="desc">{escape(" ".join(desc))}</desc>\n'
        + "\n".join(items)
        + "\n</svg>\n"
    )


if __name__ == "__main__":
    (HERE / "models.svg").write_text(plot())

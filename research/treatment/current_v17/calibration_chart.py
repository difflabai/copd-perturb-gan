"""Chart the locked drug choices separately from the RNA identification test."""

import csv
import hashlib
import json

from .comparators_chart import GRAY, HERE, INK, OCHRE, STUDY, TEAL, Canvas

P = HERE / "calibration"
KEY = "Chemistry + ParticleGAN"


def verified(name):
    path = P / name
    record = json.loads((P / "evaluation.json").read_text())
    if (
        hashlib.sha256(path.read_bytes()).hexdigest()
        != record[str(path.relative_to(HERE.parents[1]))]
    ):
        raise ValueError(f"Changed calibration chart data in {name}")
    with path.open(encoding="utf-8", newline="") as fh:
        rows = [r for r in csv.DictReader(fh) if float(r["fraction"]) == 1]
    by = {r["method"]: r for r in rows}
    if len(by) != len(rows):
        raise ValueError(f"Duplicate chart method in {name}")
    return by


def rows():
    sel = verified("summary.csv")
    match = verified("recognition.csv")
    if any(int(r["picked"]) != 10 or int(r["unknown"]) > 0 for r in sel.values()):
        raise ValueError("Expect complete selections of ten")
    order = [KEY, "Chemistry", "Repeat"]
    head = sel[KEY]
    if any(
        (r["choices"], r["total_hits"]) != (head["choices"], head["total_hits"])
        for r in sel.values()
    ):
        raise ValueError("Different panels")
    hits = [int(sel[k]["hits"]) for k in order[:2]]
    acc = [float(match[k]["accuracy"]) for k in order]
    if not all(0 <= n <= 10 for n in hits) or not all(0 <= x <= 1 for x in acc):
        raise ValueError("Invalid count or accuracy")
    return int(head["choices"]), int(head["total_hits"]), hits, acc


def bar(c, y, name, value, label, shade, dotted=False):
    c.text(20, y, name, 18, 600, INK)
    c.parts.append(
        f'<rect x="213" y="{y - 15}" width="205" height="16" rx="4" fill="#dce7eb"/>'
    )
    c.parts.append(
        f'<rect x="213" y="{y - 15}" width="{205 * value:.2f}" height="16" rx="4" fill="{shade}"/>'
    )
    if dotted:
        c.parts.append(
            f'<path d="M315.5 {y - 21}v28" stroke="#123346" stroke-width="3" stroke-dasharray="3,2"/>'
        )
        if value >= 0.5:
            c.parts.append(
                f'<path d="M315.5 {y - 15}v16" stroke="white" stroke-width="3" stroke-dasharray="3,2"/>'
            )
    c.text(475, y, label, 20, 700, shade, True)


def render():
    n, h, hits, acc = rows()
    site, unit, definition = {
        "copd": (
            "Airway cells",
            "tests",
            "Both lab readings had to move the right way.",
        ),
        "osteo": (
            "Blood cells",
            "drugs",
            "All three donors had to pass the RNA checks.",
        ),
        "alz": (
            "Neural cells",
            "drugs",
            "The average had to pass at both concentrations.",
        ),
    }[STUDY]
    title = "How many of ten picks passed?"
    desc = (
        f"{site}. {h} of {n} {unit} passed overall. Adding ParticleGAN and CellGemma yielded {hits[0]} passes in ten versus {hits[1]} for chemical structure alone. "
        f"Matching two drugs to RNA profiles scored {acc[0]:.1%} versus {acc[1]:.1%}. A second measurement scored {acc[2]:.1%}."
    )
    c = Canvas(513, title, desc)
    c.text(20, 33, f"{site}  ·  {h} of {n} {unit} passed overall", 19, 700, TEAL)
    c.text(20, 75, title, 27, 700)
    c.text(20, 107, definition, 19, 400, GRAY)
    labels = ["Combined model", "Chemistry alone", "Lab repeat"]
    color = [TEAL, "#46627d", OCHRE]
    for i, x in enumerate(hits):
        bar(c, 151 + i * 40, labels[i], x / 10, f"{x} of 10", color[i])
    c.text(
        20, 230, "The model adds ParticleGAN and CellGemma to chemistry.", 18, 400, GRAY
    )
    c.rule(253)
    c.text(20, 292, "Could we tell two drugs apart?", 26, 700)
    c.text(
        20, 322, "Match the drugs to two RNA results. Guessing gets 50%.", 18, 400, GRAY
    )
    for i, x in enumerate(acc):
        bar(c, 365 + i * 40, labels[i], x, f"{x:.1%}", color[i], True)
    c.text(
        20,
        488,
        "We tested RNA changes. Patient benefit is still unknown.",
        18,
        400,
        GRAY,
    )
    return c.finish()

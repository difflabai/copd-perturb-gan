"""Contrast agreement between model runs with inhalers actually given to people."""

import csv
from pathlib import Path

from .comparators_chart import GRAY, INK, OCHRE, TEAL, Canvas

P = Path(__file__).parent / "inhaler_decoder"
TRIALS = [
    ("DISARM", "Budesonide · COPD"),
    ("Healthy", "Budesonide · healthy"),
    ("salmeterol_6mo", "Salmeterol · 6 months"),
    ("salmeterol_30mo", "Salmeterol · 30 months"),
]


def read(file):
    with (P / file).open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


def results():
    repeated = {
        a["state"]: int(a["closest"])
        for a in read("cells/repeat.csv")
        if a["rule"] == "decoded"
        and a["draw"] == "mean"
        and a["direction"] == "original"
    }
    rows = [
        a
        for a in read("summary.csv")
        if a["method"] == "generated.decoded"
        and a["sample"] == "original"
        and a["panel"] == "all"
    ]
    ranks = {r["study"]: int(r["rank"]) for r in rows}
    if (
        len(rows) != len(ranks)
        or set(ranks) != {k for k, _ in TRIALS}
        or set(repeated) != {"generated", "direct", "projected"}
        or any(int(a["n"]) != 29 or not 1 <= int(a["rank"]) <= 29 for a in rows)
    ):
        raise ValueError("Changed study or budget")
    return repeated, ranks


def render():
    matches, ranks = results()
    title = "Can we tell which inhaler was used?"
    detail = (
        "The same model picked out "
        + str(matches["generated"])
        + " of seven repeat drugs. In samples from people, the actual drug’s rank out of 29 was "
        + ", ".join(label + " " + str(ranks[key]) for key, label in TRIALS)
        + "."
    )
    s = Canvas(585, title, detail)
    s.text(20, 40, title, 25, 700)
    s.text(20, 79, "Which model answers matched on repeat?", 22, 700)
    for i, (state, name) in enumerate(
        [
            ("generated", "ParticleGAN tissue"),
            ("direct", "Measured tissue"),
            ("projected", "Compressed tissue"),
        ]
    ):
        y = 120 + i * 38
        s.text(20, y, name, 20, 400, INK)
        for j in range(7):
            color = TEAL if j < matches[state] else "#d8e3e9"
            s.parts.append(
                f'<rect x="{224 + j * 32}" y="{y - 17}" width="26" height="17" rx="3" fill="{color}"/>'
            )
        s.text(465, y, f"{matches[state]} / 7", 20, 700, TEAL)
    s.rule(220)
    s.text(20, 257, "What happened in airway samples?", 23, 700)
    s.text(20, 290, "Actual drug’s rank with ParticleGAN and CellGemma", 19, 400, GRAY)
    s.text(20, 334, "Study", 20, 700, INK)
    s.text(279, 334, "1st", 19, 700, TEAL, True)
    s.text(494, 334, "29th", 19, 700, GRAY, True)
    for i, (study, name) in enumerate(TRIALS):
        y = 379 + i * 45
        rank = ranks[study]
        x = 279 + (rank - 1) * 215 / 28
        s.text(20, y, name, 20, 400)
        s.parts.append(
            f'<path d="M279 {y - 7} H494" stroke="#c5d5dc" stroke-width="4" stroke-linecap="round"/>'
        )
        s.parts.append(
            f'<rect x="274" y="{y - 17}" width="10" height="20" rx="2" fill="{TEAL}"/>'
        )
        color = TEAL if rank == 1 else OCHRE
        s.parts.append(
            f'<circle cx="{x:.2f}" cy="{y - 7}" r="18" fill="{color}" stroke="#fff" stroke-width="2"/>'
        )
        s.text(round(x, 2), y - 1, rank, 18, 700, "#ffffff", True)
    s.text(
        20, 561, "First place means the closest match among 29 drugs.", 19, 400, GRAY
    )
    return s.finish()

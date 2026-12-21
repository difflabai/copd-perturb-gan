"""Draw budesonide ranks on the same nine drugs. Read only fixed aggregate outputs."""

import csv
import json
from pathlib import Path

from .comparators_chart import GRAY, INK, OCHRE, TEAL, Canvas

HERE = Path(__file__).resolve().parent
P = HERE / "inhaler"


def rows():
    with (P / "ranks.csv").open() as stream:
        ranks = [
            r
            for r in csv.DictReader(stream)
            if r["state"] == "generated"
            and r["selection"] == "all"
            and r["scale"] == "original"
            and r["drug"] == "budesonide"
        ]
    with (P / "robustness/trim.csv").open() as stream:
        (one,) = [
            r
            for r in csv.DictReader(stream)
            if r["study"] == r["applied"] == "DISARM"
            and r["state"] == "generated"
            and r["panel"] == "all"
            and r["removed"] == "1"
        ]
    with (P / "robustness/concentration.csv").open() as stream:
        (measure,) = [
            r
            for r in csv.DictReader(stream)
            if r["study"] == "DISARM"
            and r["state"] == "generated"
            and r["panel"] == "all"
        ]

    def get(study, panel):
        (r,) = [t for t in ranks if t["study"] == study and t["panel"] == panel]
        return int(r["genes"]), int(r["rank"])

    size, best = get("DISARM", "all")
    subset, small = get("DISARM", "small")
    remaining = int(one["remaining"])
    worst = int(one["rank"])
    alt, last = get("Healthy", "all")
    if (
        alt != size
        or size != remaining + 1
        or measure["positive"] != "VIM"
        or measure["strongest"] != "VIM"
        or json.loads((P / "decision.json").read_text())["identify"]["generated"]
    ):
        raise ValueError("Review text and gene selection")
    return [
        (f"{size:,} genes", best),
        ("Leave out VIM", worst),
        (f"{subset:,} shared genes", small),
        ("Healthy volunteers", last),
    ], float(measure["first_share"])


def render():
    points, share = rows()
    title = "Can we tell which drug people got?"
    desc = (
        "ParticleGAN and CellGemma compared nine drug predictions with the airway change after adding budesonide. The first three rows use people with COPD. "
        + " ".join(f"{name}, rank {r} of 9." for name, r in points)
    )
    c = Canvas(428, title, desc)
    c.text(21, 37, title, 25, 700)
    c.text(21, 66, "Budesonide’s rank among nine drug predictions", 19, 400, GRAY)
    c.text(21, 106, "COPD  ·  12 weeks", 18, 700)
    for j in range(9):
        c.text(230 + 29 * j, 106, j + 1, 17, 600, GRAY, True)
    for i, (label, r) in enumerate(points):
        y = 144 + 49 * i + (41 if i == 3 else 0)
        if i == 3:
            c.rule(y - 60)
            c.text(21, y - 29, "Separate study  ·  6 hours  ·  9,912 genes", 18, 700)
        c.text(21, y + 6, label, 19, 500)
        for j in range(1, 10):
            xx = 230 + 29 * (j - 1)
            if j == r:
                ink = TEAL if r == 1 else OCHRE
                c.parts.append(f'<circle cx="{xx}" cy="{y}" r="13" fill="{ink}"/>')
                c.text(xx, y + 6, j, 17, 700, "#ffffff", True)
            else:
                c.parts.append(f'<circle cx="{xx}" cy="{y}" r="4" fill="#a9bac4"/>')
    c.rule(362)
    c.text(
        21,
        390,
        f"VIM alone accounted for {share:.0%} of the absolute match.",
        18,
        600,
        INK,
    )
    c.text(21, 414, "These studies measured changes in gene activity.", 18, 400, GRAY)
    return c.finish()

"""Draw the scoring limit using only aggregate outputs."""

import csv
import hashlib
import json
from pathlib import Path

from ..current_v17.comparators_chart import GRAY, INK, OCHRE, TEAL, Canvas

P = Path(__file__).resolve().parent / "conditional"
LEAD = "unified_v21 known 3000"
ALT = "With group alone, the biggest possible gain over pooling was 0.46%. We got 0.09%. The 5% target was out of reach on this test."


def limits():
    source = P / "limits.csv"
    if (
        json.loads((P / "limits.json").read_text())["files"][source.name]
        != hashlib.sha256(source.read_bytes()).hexdigest()
    ):
        raise ValueError("Stale lower bound")
    with source.open(newline="") as fd:
        x = {a["model"]: a for a in csv.DictReader(fd) if a["size"] == "full"}
    if len(x) != 31:
        raise ValueError("Expected 31 models")
    base = float(x["pooled"]["average"])
    best = float(x["pooled"]["minimum"])
    actual = float(x[LEAD]["average"])
    target = float(x["pooled"]["threshold"])
    gain = 100 * (1 - actual / base)
    ceiling = 100 * (1 - best / base)
    if (
        not 0 < target < best < actual < base
        or round(gain, 2) != 0.09
        or round(ceiling, 2) != 0.46
    ):
        raise ValueError("Revise limits")
    return gain, ceiling, round(100 * (1 - target / base))


def render():
    gain, ceiling, target = limits()
    title = "How much could a model improve?"
    c = Canvas(405, title, ALT)
    c.text(20, 36, title, 26, 700)
    c.text(20, 69, "First treated COPD flare-up", 20, 700, TEAL)
    c.text(20, 100, "Reduction in forecast error compared with", 20, 400, GRAY)
    c.text(20, 125, "using one curve for both treatment groups.", 20, 400, GRAY)
    for y, value, name, color in [
        (167, gain, "ParticleGAN", TEAL),
        (231, ceiling, "Best possible using group alone", INK),
        (296, target, "Target we set", OCHRE),
    ]:
        c.text(20, y, name, 19, 700, color)
        c.parts.append(
            f'<rect x="20" y="{y + 12}" width="407" height="16" rx="3" fill="#dce7eb"/>'
        )
        c.parts.append(
            f'<rect x="20" y="{y + 12}" width="{407 * value / target:.3f}" height="16" rx="3" fill="{color}"/>'
        )
        c.text(
            474,
            y + 27,
            (f"{value:.2f}%" if value != target else f"{target}%"),
            20,
            700,
            color,
            True,
        )
    c.rule(344)
    c.text(20, 370, "The middle bar uses the answers. It only", 19, 400, GRAY)
    c.text(20, 393, "shows the limit on this set of 924 records.", 19, 400, GRAY)
    return c.finish()

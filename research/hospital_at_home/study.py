"""Counts, integer reconstruction and stable analysis output."""

import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent


def load(name):
    return json.loads((ROOT / f"{name}.json").read_text())


def save(name, value, write):
    path = ROOT / f"{name}.json"
    text = json.dumps(value, indent=2, allow_nan=False) + "\n"
    if write:
        path.write_text(text)
    elif text != path.read_text():
        raise ValueError(f"{name} differs on replay")


def development():
    data = load("development")
    n = np.array(data["patients"])
    deaths = np.array(data["inhospital_deaths"])
    for size, percent, count in zip(
        n, data["inhospital_mortality_percent"], deaths, strict=True
    ):
        if size:
            possible = [
                k for k in range(size + 1) if abs(100 * k / size - percent) < 0.05000001
            ]
            if possible != [count]:
                raise ValueError("Ambiguous rounded mortality")
        elif percent is not None or count:
            raise ValueError("Nonempty highest category")
    if n.sum() != 920 or deaths.sum() != 96 or n[-1]:
        raise ValueError("Original cohort totals differ")
    return n[:-1], deaths[:-1]

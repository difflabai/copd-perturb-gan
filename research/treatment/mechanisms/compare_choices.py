"""Compare game-style proposals against registered alternatives, preserving all slots."""

import argparse
import io
import json
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
TITLES = {
    "LUNG": ("Airway", "A549", "Growth"),
    "BONE": ("Bone", "THP1", "Formation proxy"),
    "NEURON": ("Neural", "NPC", "Cell retention"),
}
PRIMARY = "ParticleGAN 20 at 1200"
ROWS = [
    (PRIMARY, "ParticleGAN"),
    ("Fresh uniform", "Fresh random"),
    ("Gaussian", "Gaussian"),
    ("Initial draw", "Best initial"),
    ("Supervised ridge", "Ridge rule"),
    ("Elite mean", "Elite mean"),
    ("Controller settings", "Game settings"),
    ("Restore variation", "Rescaled"),
    ("Linked with ParticleGAN", "Fixed link"),
    ("Linked with measured state", "Measured state"),
    ("Combined chemistry", "Chemistry"),
    ("Fingerprint", "Fingerprint"),
    ("Three neighbors", "3 neighbors"),
]
SEED2 = " (seed 251)"
DARK = "#122e42"
INK = "#395467"
MUTED = "#627580"
TEAL = "#007569"
PURPLE = "#704492"
GRAY = "#dce5ea"
AMBER = "#975106"


def load(root):
    path = Path(os.environ[root]) / "research"
    folder = path / "treatment" / "mechanisms"
    tables = []
    for kind, entry, filename, k in [
        ("search", "search", "test.csv", 10),
        ("function", "phenotype", "results.csv", 5),
    ]:
        reg = path / "rounds" / ("2026-12-12-" + entry)
        actual = pd.read_csv(reg / "outcomes.csv", keep_default_na=False).set_index(
            "id", verify_integrity=True
        )
        select = json.loads((reg / "picks.json").read_text())
        rows = pd.read_csv(folder / kind / filename, keep_default_na=False).set_index(
            "method", verify_integrity=True
        )
        if set(select) != set(rows.index):
            raise ValueError("Method list")
        for name, ids in select.items():
            y = actual.loc[ids, "outcome"]
            if (
                len(y) != k
                or len(set(ids)) != k
                or y.eq("pass").sum() != rows.at[name, "hits"]
                or y.ne("fail").sum() != rows.at[name, "upper"]
            ):
                raise ValueError("Unverified result")
        tables.append(rows)
    return tables


def render(inputs):
    fig = plt.figure(figsize=(14.4, 9), facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 1440), ylim=(900, 0))
    ax.set_axis_off()

    def txt(x, y, s, size=11, c=INK, b=False, side="left"):
        ax.text(
            x,
            y,
            s,
            ha=side,
            va="center",
            fontsize=size,
            color=c,
            fontweight="bold" if b else "normal",
        )

    def box(x, y, w, h, color):
        ax.add_patch(Rectangle((x, y), w, h, facecolor=color, lw=0))

    def tiles(x, y, k, n, u, c):
        if not 0 <= n <= u <= k:
            raise ValueError("Invalid range")
        for i in range(k):
            col = c if i < n else (AMBER if i < u else GRAY)
            box(x + 13 * i, y - 7, 10.5, 14, col)
            if i >= n and i < u:
                box(x + 13 * i + 2, y - 5, 6.5, 10, "white")
        txt(x + 13 * k + 4, y, f"{n}", 11, c, True)

    txt(48, 44, "Can a learned rule choose better experiments?", 22, DARK, True)
    txt(
        48,
        82,
        "Each row has the same budget. Each square is one slot. Counts include only measured hits at the chosen exposure.",
        12,
    )
    txt(48, 124, "Ranking method", 12, DARK, True)
    for i, (tag, (title, rna, func)) in enumerate(TITLES.items()):
        x = 320 + 366 * i
        txt(x, 125, title, 16, DARK, True)
        txt(x, 155, rna + " · RNA / 10", 11, TEAL, True)
        txt(x + 182, 155, func + " / 5", 11, PURPLE, True)
    box(48, 173, 1328, 1, GRAY)
    groups = [
        ("Learned preferences", ROWS[:6]),
        ("Generator checks", ROWS[6:8]),
        ("Fixed comparisons", ROWS[8:]),
    ]
    targets = []
    y = 193
    for title, group in groups:
        txt(48, y, title.upper(), 9, MUTED, True)
        y += 28
        for rule, caption in group:
            if rule == PRIMARY:
                box(35, y - 15, 1340, 30, "#edf6f5")
            txt(48, y, caption, 11, DARK, rule == PRIMARY)
            for j, (rna, fun) in enumerate(inputs.values()):
                x = 320 + 366 * j
                for i, (k, t, c) in enumerate([(10, rna, TEAL), (5, fun, PURPLE)]):
                    row = t.loc[rule]
                    tiles(x + 182 * i, y, k, int(row.hits), int(row.upper), c)
                    if rule == PRIMARY:
                        targets.append((x + 182 * i, y, c))
            y += 31
        y += 11
    if len(targets) != 6:
        raise ValueError("Primary missing")
    box(48, 691, 1328, 1, GRAY)
    txt(48, 714, "REPEAT SEARCH", 9, MUTED, True)
    txt(48, 744, "ParticleGAN · second seed", 11, DARK, True)
    for j, (rna, fun) in enumerate(inputs.values()):
        x = 320 + 366 * j
        for i, (k, t, c) in enumerate([(10, rna, TEAL), (5, fun, PURPLE)]):
            row = t.loc[PRIMARY + SEED2]
            tiles(x + 182 * i, 744, k, int(row.hits), int(row.upper), c)
    box(48, 775, 1328, 1, GRAY)
    for x, col, n in [
        (48, TEAL, "RNA hit"),
        (180, PURPLE, "Cell assay hit"),
        (365, GRAY, "Miss"),
        (478, AMBER, "Unresolved"),
    ]:
        box(x, 795, 11, 14, col)
        if col == AMBER:
            box(x + 2, 797, 7, 10, "white")
        txt(x + 20, 802, n, 10)
    txt(
        48,
        837,
        "RNA tests used held-out chemical families. Cell assays reused historical data and the same fitted preferences. The endpoints differ by column.",
        10,
    )
    txt(
        48,
        863,
        "The bone assay requires ALP and two metabolic checks. The neural assay includes supporting cells. No column measures patient benefit.",
        10,
    )
    buf = io.BytesIO()
    fig.savefig(buf, dpi=144, format="png", metadata={"Software": "DiffLab"})
    plt.close(fig)
    return buf.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    a = parser.parse_args()
    dest = HERE / "comparison.png"
    data = render({k: load(k) for k in TITLES})
    if a.write:
        dest.write_bytes(data)
    if dest.read_bytes() != data:
        raise ValueError("Changed figure")

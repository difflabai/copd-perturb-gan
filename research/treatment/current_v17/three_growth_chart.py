"""Check both kinds of follow-up before drawing the pathway for 774 compounds."""

import argparse
import html
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
P = HERE / "three/growth"
DEST = HERE.parents[2] / "docs/airway-retest.svg"
FRESH = "repurchase_increased_growth"
AREA = "increased_bronchosphere_area"
COLONY = "increased_colony_formation"


def facts():
    x = pd.read_csv(P / "observations.csv")
    z = pd.read_csv(P / "choices.csv.gz")
    a = z[z.fraction == 1].merge(x[["key", "hit", "entry"]], on="key", validate="m:1")

    def picks(name):
        t = a[a.rule == name]
        if len(t) != 20 or t.key.nunique() != 20:
            raise ValueError("Wrong budget")
        return t

    full, raw, no, starter = [
        picks(n)
        for n in (
            "ParticleGAN",
            "First score",
            "Without first / ParticleGAN",
            "Without first / Starting winner",
        )
    ]
    q = x[x.hit]
    later = x.loc[x[FRESH].eq(1)]
    lone = {"Luteolin"}
    if (
        len(x) != 774
        or not x.hit.equals(x.donor2a > 1.96)
        or len(q) != 10
        or set(full.key) != set(raw.key)
        or not set(q.key) <= set(raw.key)
        or not x.hit.equals(x[FRESH].notna())
        or len(later) != 4
        or later[AREA].count() != 4
        or later[AREA].sum() != 2
        or later[COLONY].count() != 2
        or set(later.loc[later[AREA].eq(1) & later[COLONY].eq(1), "entry"]) != lone
        or any(set(t.loc[t.hit, "entry"]) != lone for t in [no, starter])
    ):
        raise ValueError("Growth or follow-up changed")


def chart():
    facts()
    pieces = [
        '<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc" width="636" height="606" viewBox="0 0 424 404" font-family="Arial, Liberation Sans, sans-serif">',
        '<title id="title">Which airway results held up?</title>',
        '<desc id="desc">The first donor and ParticleGAN chose the same twenty from 774 compounds. Ten were high in the second donor, four repeated with fresh material, and two also produced larger clusters. Without the first reading the model and starting rule each found one high reading, luteolin.</desc>',
        '<rect width="424" height="404" rx="11" fill="#f3f8f7"/>',
    ]

    def text(x, y, s, sz=17, bold=False, color="#153f47", anchor="start"):
        pieces.append(
            f'<text x="{x}" y="{y}" font-size="{sz}" fill="{color}" font-weight="{700 if bold else 400}" text-anchor="{anchor}">{html.escape(s)}</text>'
        )

    text(16, 34, "Which results held up?", 23, True)
    text(16, 62, "The first donor and ParticleGAN chose", 17)
    text(16, 85, "the same 20 of 774 compounds.", 17)
    for i, (label, n) in enumerate(
        [
            ("Selected", 20),
            ("High in donor 2", 10),
            ("High on retest", 4),
            ("Larger clusters", 2),
        ]
    ):
        y = 118 + i * 36
        text(16, y + 5, label, 16, i == 3)
        for j in range(20):
            fill = ("#09665b" if i >= 2 else "#3a6385") if j < n else "#dce9e7"
            pieces.append(
                f'<rect x="{149 + 11 * j}" y="{y - 10}" width="9" height="19" fill="{fill}" rx="2"/>'
            )
        text(407, y + 6, str(n), 18, True, anchor="end")
    text(16, 269, "Luteolin and leflunomide", 19, True, "#09665b")
    text(16, 294, "Only these two gave larger clusters.", 17)
    pieces.append('<path d="M16 312h392" stroke="#aac5c3" stroke-width="1.2"/>')
    text(16, 338, "Without the first reading", 18, True)
    text(16, 362, "The model found one high result in 20,", 17)
    text(16, 385, "luteolin. The starting rule found it too.", 17)
    return "\n".join([*pieces, "</svg>", ""])


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--check", action="store_true")
    if a.parse_args().check:
        if chart() != DEST.read_text():
            raise ValueError("Changed chart")
    else:
        DEST.write_text(chart())

"""Show the five compounds selected without and with related examples."""

import argparse
import html
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
P = HERE / "library"
OUT = HERE.parents[2] / "docs/library-growth.svg"
ROWS = [
    ("Starting winner", "Starting rule"),
    ("ParticleGAN", "ParticleGAN"),
    ("Without neural / ParticleGAN", "No CellGemma"),
    ("Measured ridge", "CellGemma¹"),
    ("Morgan ridge", "Chemistry²"),
]


def data():
    q = pd.read_csv(P / "graded.csv.gz")
    return q[q.source.eq("Donor 1") & q.fraction.eq(1) & q.subset.eq("All")]


def counts(t):
    x = pd.read_csv(P / "observations.csv").set_index("key", verify_integrity=True)
    if (
        len(x) != 113
        or x.hit.sum() != 9
        or not (x.hit.eq(x.z > 1.96) & x.hit_low.eq(x.z_low > 1.96)).all()
    ):
        raise ValueError("Screen changed")
    rows = []
    for name, alias in ROWS:
        results = []
        for mode in ["strict", "all"]:
            q = t[t.scenario.eq(mode) & t.rule.eq(name)]
            if sorted(q["rank"]) != list(range(1, 6)) or q.key.nunique() != 5:
                raise ValueError("Broken budget")
            r = x.loc[q.key]
            if not q.hit.tolist() == r.hit.tolist():
                raise ValueError("Mismatch")
            if mode == "strict" and name == "Morgan ridge":
                h = r[r.hit]
                if not (
                    set(h.name) == {"Apigenin", "Genistein", "Resveratrol"}
                    and h.fresh.eq(1).all()
                    and not h.hit_low.any()
                ):
                    raise ValueError("Caption outdated")
            results.append(int(r.hit.sum()))
        rows.append((alias, *results))
    return rows


def chart():
    rows = counts(data())
    title = "Did similar drugs help?"
    desc = ". ".join(
        f"{name} found {u} without and {v} with relatives" for name, u, v in rows
    )
    ink, teal, grey = "#173b43", "#06665d", "#475d6c"
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="672" height="618" viewBox="0 0 448 412" font-family="Arial, sans-serif" role="img" aria-labelledby="title desc">',
        f'<title id="title">{title}</title><desc id="desc">In five choices. {desc}. 5 µM, one donor. A growth signal does not measure breathing.</desc>',
        '<rect width="448" height="412" rx="12" fill="#f1f7f6"/>',
    ]

    def txt(x, y, t, size=17, bold=False, col=ink, align="start"):
        parts.append(
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" fill="{col}" text-anchor="{align}">{html.escape(str(t))}</text>'
        )

    txt(16, 34, title, 23, True)
    txt(16, 61, "Higher growth in five picks from 113 compounds", 17)
    txt(16, 98, "How we chose", 16, True)
    for x, k in [(218, "No relatives"), (362, "With relatives")]:
        txt(x, 98, k, 16, True, ink, "middle")
    for i, (name, u, v) in enumerate(rows):
        y = 132 + 32 * i
        bold = name == "ParticleGAN"
        if bold:
            parts.append(
                f'<rect x="8" y="{y - 21}" width="432" height="29" rx="5" fill="#cde9e3"/>'
            )
        txt(16, y, name, 16, bold)
        for x, n in [(169, u), (313, v)]:
            for j in range(5):
                c = teal if j < n else "#b9c9cb"
                parts.append(
                    f'<circle cx="{x + 18 * j}" cy="{y - 6}" r="7" fill="{c}"/>'
                )
            txt(x + 100, y, n, 18, True, ink, "middle")
    txt(16, 297, "The chemistry rule found three at 5 µM.", 18, True)
    txt(16, 321, "All repeated with fresh material.", 18, True)
    txt(16, 345, "None cleared the cutoff at 0.5 µM.", 18, True)
    txt(16, 374, "¹ Measured cell state.   ² Morgan fingerprints.", 15, False, grey)
    txt(16, 395, "This test used one donor and measured cell growth.", 15, False, grey)
    return "\n".join(parts + ["</svg>", ""])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    s = chart()
    if p.parse_args().check:
        if OUT.read_text() != s:
            raise ValueError("Chart changed")
    else:
        OUT.write_text(s)

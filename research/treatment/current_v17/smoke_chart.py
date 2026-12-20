"""Checked scale for the three donor directions, separate from drug responses."""

import argparse
import html
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
P = HERE / "smoke"
OUT = HERE.parents[2] / "docs/smoke.svg"
ROWS = [
    ("Exposure", "Common", "Smoke · 839"),
    ("Exposure", "Full", "Smoke · 11,980"),
    ("COPD", "Common", "COPD · 839"),
    ("COPD", "Full", "COPD · 11,980"),
]


def data():
    return pd.read_csv(P / "donors.csv")


def scores(x):
    w = x[x.people.eq("both") & x.day.eq(21) & x["size"].eq("all")]
    z = pd.read_csv(P / "comparisons.csv")
    s = z[z.people.eq("both") & z.day.eq(21) & z["size"].eq("all")].set_index(
        ["training", "panel", "method"], verify_integrity=True
    )
    out = []
    for train, panel, label in ROWS:
        a = w[w.training.eq(train) & w.panel.eq(panel)]
        if not a.genes.eq(839 if panel == "Common" else 11980).all():
            raise ValueError("Panel changed")
        for k in ["ParticleGAN", "compressed", "direct"]:
            t = a[a.method.eq(k)].set_index("person", verify_integrity=True)
            if sorted(t.index) != [1, 2, 3] or not t.cosine.between(-1, 1).all():
                raise ValueError("Missing donor")
            np.testing.assert_allclose(
                t.cosine.mean(), s.at[(train, panel, k), "average"], atol=1e-9
            )
            if k == "ParticleGAN":
                out.append((label, t.cosine.mean(), int((t.cosine > 0).sum())))
    return out


def chart():
    rows = scores(data())
    title = "Did ParticleGAN recognize smoke?"
    desc = ". ".join(
        f"{label} genes. Mean agreement {a:+.3f}, {n} of three donors above zero"
        for label, a, n in rows
    )
    ink, teal, rust, muted = "#143e45", "#086559", "#9e4a06", "#49616a"
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="672" height="591" viewBox="0 0 448 394" font-family="Arial, sans-serif" role="img" aria-labelledby="title desc">',
        f'<title id="title">{title}</title><desc id="desc">{desc}. Larger positive scores point the same way. No treatment tested.</desc>',
        '<rect width="448" height="394" rx="12" fill="#f1f7f6"/>',
    ]

    def txt(x, y, t, size=17, bold=False, col=ink, align="start"):
        svg.append(
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" fill="{col}" text-anchor="{align}">{html.escape(str(t))}</text>'
        )

    txt(16, 34, title, 22, True)
    txt(16, 61, "RNA changes after 21 days in three donors", 17)
    txt(16, 99, "Model · genes", 16, True)
    txt(215, 99, "No match", 14, False, muted, "middle")
    txt(430, 99, "Agreement", 16, True, ink, "end")
    svg.append('<path d="M215 109V263" stroke="#6d848a" stroke-width="1.3"/>')
    for i, (name, v, n) in enumerate(rows):
        y = 137 + 37 * i
        col = teal if v >= 0 else rust
        txt(16, y, name, 16)
        svg.append(
            f'<rect x="{215 + min(v, 0) * 236:.2f}" y="{y - 15}" width="{abs(v) * 236:.2f}" height="17" fill="{col}" rx="1"/>'
        )
        txt(429, y, f"{v:+.3f}".replace("-", "−"), 18, True, col, "end")
    txt(16, 291, "The smoke model agreed in all three.", 19, True)
    txt(16, 317, "The COPD model changed direction", 18, True)
    txt(16, 340, "when we used more genes.", 18, True)
    txt(
        16,
        372,
        "Scores range from −1 to +1. Zero means no alignment.",
        15,
        False,
        muted,
    )
    return "\n".join(svg + ["</svg>", ""])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    s = chart()
    if p.parse_args().check:
        if OUT.read_text() != s:
            raise ValueError("Chart changed")
    else:
        OUT.write_text(s)

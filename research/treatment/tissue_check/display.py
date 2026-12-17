"""Show the tissue control in terms of the group actually tested."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALT = "Among 36 people, the smoking-matched score aligned with the treatment response at +0.324. The original measured score was −0.066 and the ParticleGAN score −0.064. These scores measure gene activity."


def rows(filename):
    with (HERE / filename).open(newline="", encoding="utf8") as f:
        return list(csv.DictReader(f))


def svg():
    parts = []
    src = rows("trial.csv")
    used = {
        r["view"]: r
        for r in src
        if r["group"] == "FOR/BUD"
        and r["subset"] == "stratified"
        and r["scale"] == "original"
    }
    x0 = 123
    factor = 590
    items = [
        ("six smoking comparisons", "Matched smoking history", "#0b685f"),
        ("direct", "Original measured score", "#8d482c"),
        ("separate", "Original ParticleGAN score", "#8d482c"),
    ]
    if [round(float(used[k]["cosine"]), 3) for k, _, _ in items] != [
        0.324,
        -0.066,
        -0.064,
    ]:
        raise ValueError("New response")
    parts.append(
        f'<line x1="{x0}" y1="97" x2="{x0}" y2="291" stroke="#657d7c" stroke-dasharray="3 4" />'
    )
    for index, (key, label, color) in enumerate(items):
        y = 117 + 72 * index
        row = used[key]
        v, lo, hi = [float(row[j]) for j in ["cosine", "low", "high"]]
        x, a, b = [x0 + q * factor for q in [v, lo, hi]]
        number = f"{v:+.3f}".replace("-", "−")
        parts.append(f"""<g transform="translate(0,{y})">
        <rect x="16" y="-22" width="396" height="26" fill="#f5f9f7"/>
        <text x="22" font-size="17" font-weight="600">{label}</text>
        <text x="406" text-anchor="end" font-size="18" font-weight="700" fill="{color}">{number}</text>
        <line x1="35" x2="388" y1="23" y2="23" stroke="#dbe4e1" stroke-width="2"/>
        <line x1="{a:.3f}" x2="{b:.3f}" y1="23" y2="23" stroke="{color}" stroke-width="4" stroke-linecap="round"/>
        <circle cy="23" cx="{x:.3f}" r="7" fill="{color}" stroke="white" stroke-width="1.5"/>
        </g>""")
    parts.append(
        '<g font-size="15" text-anchor="middle"><text x="64" y="311">−0.1</text><text x="123" y="311">0</text><text x="241" y="311">+0.2</text><text x="359" y="311">+0.4</text><text x="217" y="336">Toward the comparison group →</text></g>'
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="428" height="354" viewBox="0 0 428 354" role="img" aria-labelledby="title desc">
<title id="title">Adding budesonide to formoterol</title>
<desc id="desc">{ALT}</desc>
<rect width="428" height="354" rx="16" fill="#f5f9f7"/>
<g font-family="Arial, sans-serif" fill="#163438">
<text x="22" y="36" font-size="21" font-weight="700">Adding budesonide to formoterol</text>
<text x="22" y="63" font-size="16" fill="#40575e">36 people with COPD · 12 weeks</text>
{"".join(parts)}
</g></svg>
"""


def section(url):
    repo = url + "/blob/main/research/treatment/tissue_check/"
    return f"""
  <details id="tissue-check">
    <summary>Can our test spot a response to an inhaler?</summary>
    <p><strong>Matching smoking history helped us spot a drug response.</strong> In a separate trial, our revised gene score picked up a change after adding budesonide. The original score pointed the other way.</p>
    <p>We compared airway samples before and after treatment in 16 people who added budesonide and 20 who took formoterol alone. The new score compares people with COPD to people with similar smoking histories.</p>
    <figure style="margin:1rem 0"><a href="tissue-check.svg"><img src="tissue-check.svg" alt="{ALT}" width="428" height="354" style="height:auto;width:100%;max-width:31rem"></a><figcaption>A positive score means gene activity moved toward the comparison group without COPD. The lines show 95% intervals from resampling people. This scale can’t tell us how much someone’s breathing changed.</figcaption></figure>
    <p>The result was less certain when we kept only people whose smoking status stayed the same. We measured gene activity. We still need to check whether the score can pick out drugs that help people breathe or stay active.</p>
    <p><a href="{repo}README.md">How we checked</a> · <a href="tissue-check.csv">Download the comparisons</a> · <a href="{repo}EXPOSURE.md">Would better lung measurements help?</a></p>
  </details>
"""

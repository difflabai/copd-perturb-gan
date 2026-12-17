"""A small comparison that also works on mobile and without scripts."""

import csv
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LABEL = "Average treated flare-ups per person per year"
TITLE = "The trials gave different estimates"
ALT = "Annual flare-up rates with simvastatin and placebo were 1.36 and 1.39 in STATCOPE, and 1.45 and 1.90 in Austria."
ROWS = [
    ["Larger study · STATCOPE", "Simvastatin", "1.36", "Placebo", "1.39"],
    ["Smaller study · Austria", "Simvastatin", "1.45", "Placebo", "1.90"],
]
LIMIT = 2
HEIGHT = 318


def read(name):
    with (ROOT / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def values():
    (other,) = read("published.csv")
    return [
        [s["value"] for s in read("statcope.csv")[:2]],
        [other["treated_rate"], other["placebo_rate"]],
    ]


def svg():
    if [r[2::2] for r in ROWS] != values():
        raise ValueError("Stale comparison")
    pic = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 428 {HEIGHT}" width="428" height="{HEIGHT}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{escape(TITLE)}</title><desc id="desc">{escape(ALT)}</desc>',
        f'<rect width="428" height="{HEIGHT}" fill="#f3f7f6" rx="12"/>',
        '<g font-family="system-ui,sans-serif" font-size="16" fill="#163836">',
        f'<text x="17" y="32" font-weight="700" font-size="19">{escape(TITLE)}</text>',
        f'<text x="17" y="58">{escape(LABEL)}</text>',
    ]
    y = 94
    for row in ROWS:
        pic.append(
            f'<text x="17" y="{y}" font-size="17" font-weight="700">{escape(row[0])}</text>'
        )
        for label, value in zip(row[1::2], row[2::2], strict=True):
            y += 32
            color = "#55677c" if label == "Placebo" else "#206c64"
            width = 224 * float(value) / LIMIT
            pic.extend(
                [
                    f'<text x="17" y="{y}">{label}</text>',
                    f'<rect x="126" y="{y - 14}" width="{width:.2f}" height="17" rx="2" fill="{color}"/>',
                    f'<text x="{135 + width:.2f}" y="{y}" font-weight="650">{value}</text>',
                ]
            )
        y += 43
    pic.extend(
        [
            f'<path d="M17 {HEIGHT - 46}H411" stroke="#c2d2ce"/>',
            f'<text x="17" y="{HEIGHT - 18}">Fewer flare-ups would be better.</text>',
            "</g></svg>",
        ]
    )
    return "\n".join(pic) + "\n"


def note(key):
    if key == "CHEMBL1064":
        return '<span class="human-note"><a href="#matched-trials">Did simvastatin prevent flare-ups?</a></span>'
    return ""


def section(url):
    link = url + "/blob/main/research/treatment/matched_trials/"
    return f"""
  <details id="matched-trials">
    <summary>Did simvastatin prevent COPD flare-ups?</summary>
    <p><strong>The larger trial found little difference.</strong> The smaller trial found fewer flare-ups with simvastatin. Together they leave a benefit uncertain.</p>
    <figure style="margin:1rem 0"><a href="matched-trials.svg"><img src="matched-trials.svg" width="428" height="{HEIGHT}" alt="{escape(ALT)}" style="height:auto;width:100%;max-width:31rem"></a><figcaption>Flare-ups that required treatment. One person could have several. <a href="{link}serious.csv">People and events</a></figcaption></figure>
    <p>In the larger trial, 96 of 433 people on simvastatin and 97 of 452 on placebo had a serious flare-up recorded. Some had several, so the total counts of events were larger. We counted each person once for this question.</p><p>We would set simvastatin aside as a new COPD lead. One ParticleGAN run and the same run with measured cells both picked it. We still lack the two gene tests within our blood estimate.</p>
    <p><a href="{link}README.md">Compare the studies and see the limits</a> · <a href="matched-trials.csv">Combined estimates and intervals (CSV)</a></p>
  </details>
"""

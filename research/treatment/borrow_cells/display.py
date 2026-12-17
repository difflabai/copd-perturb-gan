"""Compare equal-sized lists without treating predictions as missing outcomes."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALT = "Matches in ten picks without and with the extra lab. Original test 1 and 1. Repeat check 1 and 1. Other drug families 3 and 3."
CASE = "CHEMBL601719"
NAMES = ["Without THP-1", "With THP-1"]
EXPECTED = [1, 1, 1, 1, 3, 3]


def rows(file):
    with (HERE / file).open(newline="", encoding="utf-8") as data:
        return list(csv.DictReader(data))


def counts():
    table = {(r["pool"], r["method"]): int(r["hits"]) for r in rows("methods.csv")}
    other = {
        r["method"]: int(r["hits"])
        for r in rows("history_methods.csv")
        if r["pool"] == "all"
    }
    numbers = [table[k, m] for k in ("Original", "10 µM") for m in NAMES] + [
        other[m] for m in NAMES
    ]
    if numbers != EXPECTED:
        raise ValueError("Predictions changed")
    return numbers


def svg():
    values = counts()
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="428" height="372" viewBox="0 0 428 372" role="img" aria-labelledby="t d">',
        '<title id="t">Did another lab improve our picks?</title><desc id="d">'
        + ALT
        + "</desc>",
        '<rect width="428" height="372" rx="14" fill="#f6f7f2"/>',
        '<g font-family="system-ui,sans-serif" font-size="16" fill="#193735">',
        '<text x="18" y="30" font-size="21" font-weight="700">Gene matches in ten picks</text>',
        '<text x="18" y="54">Each dot represents one choice.</text>',
    ]
    for k, title in enumerate(
        [
            "Original test · 440 drugs",
            "Repeat check · 428 drugs",
            "Other families · 231 drugs",
        ]
    ):
        y = 85 + k * 99
        parts.append(
            f'<text x="18" y="{y}" font-size="17" font-weight="700">{title}</text>'
        )
        for index, name in enumerate(["Without lab", "With lab"]):
            count = values[k * 2 + index]
            ink = ["#405a63", "#11685f"][index]
            yy = y + 25 + index * 24
            parts.append(f'<text x="18" y="{yy}">{name}</text>')
            for step in range(10):
                color = ink if step < count else "#f6f7f2"
                stroke = ink if step < count else "#879793"
                parts.append(
                    f'<circle cx="{140 + 21 * step}" cy="{yy - 6}" r="7" fill="{color}" stroke="{stroke}" stroke-width="1.5"/>'
                )
            parts.append(
                f'<text x="405" y="{yy}" text-anchor="end" font-size="18" font-weight="700" fill="{ink}">{count} / 10</text>'
            )
        if k < 2:
            parts.append(f'<path d="M18 {y + 65}h392" stroke="#d0dbd6" fill="none"/>')
    parts.append(
        '<text x="18" y="358" font-size="15">Filled dots show gene changes in cells.</text></g></svg>'
    )
    return "\n".join(parts) + "\n"


def note(key):
    if key != CASE:
        return ""
    return '<span class="human-note"><a href="#borrow-cells">Crizotinib repeated at a level that slowed cell growth.</a></span>'


def section(url):
    repo = url + "/blob/main/research/treatment/borrow_cells/"
    return f"""
  <details id="borrow-cells">
    <summary>Could data from another lab save us a lung cell test?</summary>
    <p><strong>No. We picked the same ten drugs.</strong> We tried adding leukemia cell measurements to predict which drugs would change gene activity in lung cancer cells. The same ten drugs came out on top. Only crizotinib reached our target. Cell growth was low at that level.</p>
    <figure style="margin:1rem 0"><a href="borrow-cells.svg"><img src="borrow-cells.svg" alt="{ALT}" width="428" height="372" style="height:auto;width:100%;max-width:31rem"></a><figcaption>We hid known results and picked ten drugs with and without the extra lab data. Each pair of rows covers the same drugs. The repeat check uses the original samples. The last test uses a separate group of drugs.</figcaption></figure>
    <p>Entinostat cleared both earlier gene tests in the second group. We matched its chemical structure to two human studies. The blood estimate points to four lower levels in the lung data. None of the ten readings there met our cutoff. <a href="{repo}ENTINOSTAT.md">Check the measurements</a></p>
    <p><strong>What’s still missing?</strong> Riluzole still needs two lung cell tests. This lab used 4,096 times as much drug as the higher of the two planned levels. It cannot tell us whether either will work. The lung study used cancer cells. For COPD we need evidence that airways work better after smoking damage, followed by better breathing and everyday activity in people.</p>
    <p><a href="{repo}MODELS.md">How ParticleGAN did</a> · <a href="borrow-cells.csv">Compare all 440 original drugs (CSV)</a> · <a href="{repo}history_drugs.csv">Other 231 drugs</a></p>
  </details>"""

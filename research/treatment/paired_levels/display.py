"""Render the size of the eligible panel independently of biological outcomes."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
TITLE = "How many could we compare?"
ALT = "We went from 45 to 108 medicines with two repeated levels inside the estimated blood range. None repeated the gene signal. None cleared both checks."
OLD = 45
LO = 50
MORE = 13
N = 108


def rows(f):
    with (HERE / f).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def verify():
    data = rows("all_drugs.csv")
    flags = [
        sum(r[name] == "True" for r in data)
        for name in [
            "previously_in_range",
            "recovered_by_cap",
            "added_without_predictor",
        ]
    ]
    u = [r for r in rows("outcomes.csv") if r["panel"] == "in range"]
    if (
        flags != [OLD, LO, MORE]
        or sum(flags) != N
        or len(u) != N
        or any(r["within"] != "True" for r in u)
    ):
        raise ValueError("Range")
    if sum(r["pass_direct"] == "True" for r in u) != 0 or any(
        r["both"] == "True" for r in u
    ):
        raise ValueError("Outcomes")
    if sum(r["lab"] == "Too little data" and r["high"] != "" for r in data):
        raise ValueError("Changed gaps")
    if (
        sum(r["lab"] == "Too little data" and r["uncapped_high"] != "" for r in data)
        != 141
    ):
        raise ValueError("Missing entries")
    return data


def svg():
    verify()
    blocks = []
    for i, (name, n) in enumerate(
        [("Earlier comparison", OLD), ("With lower pairs and more drugs", N)]
    ):
        y = 104 + 83 * i
        blocks.append(
            f'<g transform="translate(24,{y})"><text font-size="17" font-weight="600">{name}</text><text x="378" text-anchor="end" font-size="21" font-weight="700">{n}</text><rect y="14" width="378" height="20" rx="4" fill="#dde7e6"/><rect y="14" width="{378 * n / N:.2f}" height="20" rx="4" fill="{("#106255" if i else "#586d75")}"/></g>'
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="428" height="282" viewBox="0 0 428 282" role="img" aria-labelledby="t d"><title id="t">{TITLE}</title><desc id="d">{ALT}</desc>
<rect width="428" height="282" fill="#f4f8f7" rx="15"/>
<g font-family="Arial,sans-serif" fill="#163438">
<text x="23" y="36" font-size="22" font-weight="700">{TITLE}</text>
<text x="24" y="62" font-size="16" fill="#40575e">Two levels within the blood estimate</text>
{"".join(blocks)}
<text x="24" y="259" font-size="17" font-weight="700">No repeated gene signals.</text>
</g></svg>
"""


def section(url):
    path = url + "/blob/main/research/treatment/paired_levels/"
    return f"""
  <details id="paired-levels">
    <summary>What did 63 more comparisons tell us?</summary>
    <p><strong>We found two usable drug levels for 108 medicines.</strong> We checked the blood estimate before choosing levels and let medicines in even if an older model had no prediction for them.</p>
    <figure style="margin:1rem 0"><a href="paired-levels.svg"><img src="paired-levels.svg" alt="{ALT}" width="428" height="282" style="width:100%;height:auto;max-width:31rem"></a><figcaption>For glipizide, the old pair went up to 0.769 µM. The blood estimate was 0.034 µM. We found two lower levels, 0.0095 and 0.0285 µM, with enough repeats. The gene signal still fell short.</figcaption></figure>
    <p>The missing piece for 141 medicines is a repeated pair within the blood estimate, or a reliable estimate to compare with. We still need evidence of better airway function in people with smoking damage.</p>
    <p><strong>What stays open?</strong> 141 of the 359 incomplete comparisons had enough repeat readings if we ignored the blood estimate. None had a pair that met all the requirements. These results help us check the models. The original gaps remain.</p>
    <p><a href="{path}README.md">Compare ParticleGAN with simpler rules</a> · <a href="paired-levels.csv">Every medicine</a> · <a href="{path}REPLAY.md">Check the numbers</a></p>
  </details>
"""

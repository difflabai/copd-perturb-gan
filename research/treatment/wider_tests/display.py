"""Show what a five-pick comparison can establish."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALT = "In 691 compounds, eight met the growth target, four repeated and two also produced larger cell clusters. Seven of eight had matching gene data. Our rankings missed all seven in the first ten picks."
TITLE = "Which lab results held up?"
ROWS = [
    ["Growth in both donors, out of 691", 8],
    ["Repeated with a fresh supply", 4],
    ["Also made larger cell clusters", 2],
]
NOTE = "Of 8 hits, 7 had gene data. Our top ten had 0."


def table(name):
    with (HERE / name).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def verify():
    z = table("outcomes.csv")
    a = [r for r in z if float(r["slot"]) == 1]
    b = [r for r in a if r["repurchase_increased_growth"] == "True"]
    c = [r for r in b if r["increased_bronchosphere_area"] == "True"]
    results = [
        r
        for r in table("results.csv")
        if r["pool"] == "near" and float(r["fraction"]) == 1
    ]
    if (
        len(z) != 691
        or [len(a), len(b), len(c)] != [n for _, n in ROWS]
        or {r["name"] for r in c} != {"abacavir", "leflunomide"}
    ):
        raise ValueError("Changed growth")
    if len(results) != 14 or any(
        (int(r["n"]), int(r["hits_total"]), int(r["hits10"])) != (588, 7, 0)
        for r in results
    ):
        raise ValueError("Ranking changed")


def svg():
    verify()
    blocks = []
    for i, (label, n) in enumerate(ROWS):
        y = 103 + 68 * i
        bars = "".join(
            f'<rect x="{u * 47}" y="12" width="42" height="13" rx="3" fill="{("#106255" if u < n else "#dce7e6")}"/>'
            for u in range(8)
        )
        blocks.append(
            f'<g transform="translate(24,{y})"><text font-size="17" font-weight="600">{label}</text><text x="374" text-anchor="end" font-size="20" font-weight="700">{n}</text>{bars}</g>'
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 428 294" width="428" height="294" role="img" aria-labelledby="title desc">
<title id="title">{TITLE}</title>
<desc id="desc">{ALT}</desc>
<rect width="428" height="294" fill="#f4f8f7" rx="15"/>
<g font-family="Arial, sans-serif" fill="#163438">
<text x="23" y="35" font-weight="700" font-size="22">{TITLE}</text>
<text x="23" y="62" fill="#40575e" font-size="16">{NOTE}</text>
{"".join(blocks)}
</g></svg>
"""


def section(url):
    repo = url + "/blob/main/research/treatment/wider_tests/"
    return f"""
  <details id="wider-tests">
    <summary>Did our models find the airway growth signals?</summary>
    <p><strong>No.</strong> The lab found eight compounds that increased the growth signal in cells from both donors. Seven had matching gene data. None of our 14 rankings put one of those seven in the first ten.</p>
    <p>The combined ParticleGAN and CellGemma model first found a growth signal at pick 53. That drug, metolazone, failed when the lab tried a fresh supply.</p>
    <figure style="margin:1rem 0"><a href="wider-tests.svg"><img src="wider-tests.svg" alt="{ALT}" width="428" height="294" style="height:auto;width:100%;max-width:31rem"></a><figcaption>Abacavir and leflunomide reached the last step. Neither result tells us if damaged airways can move mucus better.</figcaption></figure>
    <p>Abacavir’s gene record left part of its chemical structure unspecified. We kept it out of the seven. The body quickly converts leflunomide to a different compound. Neither result supports a change in treatment.</p>
    <p><a href="{repo}README.md">What we checked</a> · <a href="{repo}outcomes.csv">Each compound</a> · <a href="wider-tests.csv">Download the comparison</a> · <a href="{repo}REPLAY.md">Reproduce the results</a></p>
  </details>
"""

"""Which drugs could blood measurements alone help us compare?"""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALT = "Of 85 medicines with uncertain blood levels, 44 still lacked two usable levels. 41 could be compared in at least one scenario. None passed both checks."
CASE = "CHEMBL1111"


def counts():
    with (HERE / "gaps.csv").open(encoding="utf-8", newline="") as f:
        g = list(csv.DictReader(f))
    pair = [x for x in g if int(x["wells_pairs"]) > 0]
    values = [
        len(g) - len(pair),
        len(pair),
        sum(x["wells_direct_passes"] != "None" for x in pair),
    ]
    if values != [44, 41, 0] or sum(int(x["floor_readings"]) for x in g) != 140:
        raise ValueError("Recheck blood limits")
    return values


def svg():
    values = counts()
    total = sum(values[:2])
    blocks = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="428" height="269" viewBox="0 0 428 269" role="img" aria-labelledby="t d">',
        '<title id="t">Could blood data fill the gaps?</title><desc id="d">'
        + ALT
        + "</desc>",
        '<rect width="428" height="269" rx="14" fill="#f6f7f2"/>',
        '<g font-family="system-ui,sans-serif" font-size="17" fill="#193735">',
        '<text x="18" y="32" font-size="21" font-weight="700">85 drugs with uncertain blood levels</text>',
        '<text x="18" y="59">We checked every usable pair of levels.</text>',
    ]
    for i, label in enumerate(
        ["Still missing a lab level", "Two levels in at least one scenario"]
    ):
        y = 92 + i * 61
        blocks.append(f'<text x="18" y="{y}">{label}</text>')
        blocks.append(
            f'<text x="408" y="{y}" font-weight="700" text-anchor="end">{values[i]}</text>'
        )
        blocks.append(
            f'<rect x="18" y="{y + 11}" width="390" height="14" fill="#dfe6e2" rx="4"/>'
        )
        if values[i]:
            fill = ["#95522e", "#356a70"][i]
            blocks.append(
                f'<rect x="18" y="{y + 11}" width="{390 * values[i] / total:.2f}" height="14" fill="{fill}" rx="4"/>'
            )
    blocks.extend(
        [
            '<path d="M18 201h392" stroke="#c3d0cb"/>',
            '<text x="18" y="229" font-size="20" font-weight="700">Passed both checks</text>',
            '<text x="408" y="229" font-size="22" font-weight="700" text-anchor="end">0</text>',
            '<text x="18" y="254" font-size="15">Missing tests stay open.</text></g></svg>',
        ]
    )
    return "\n".join(blocks) + "\n"


def note(key):
    if key != CASE:
        return ""
    return '<span class="human-note"><a href="#free-drug">A three-person group covered the two tests. The gene result fell short.</a></span>'


def section(url):
    repo = url + "/blob/main/research/treatment/free_drug/"
    return f"""
  <details id="free-drug">
    <summary>Could better blood data settle the missing tests?</summary>
    <p><strong>No new lead.</strong> We looked at 85 medicines where we were unsure how much drug might be free in blood. We tried every pair the lab rule could select, even giving 55 drugs without an upper estimate the whole lab range.</p>
    <figure style="margin:1rem 0"><a href="free-drug.svg"><img src="free-drug.svg" alt="{ALT}" width="428" height="269" style="height:auto;width:100%;max-width:31rem"></a><figcaption>A drug needs two levels that change gene activity enough and pass a separate cell growth check. A possible pair can still be too high for people.</figcaption></figure>
    <p><strong>Ambrisentan.</strong> Only one of four study averages covered both lung cell tests at our reference estimate. That average came from three people. The drug missed the gene target at both levels.</p>
    <p><strong>What would help?</strong> Riluzole still needs two lower gene tests. Two labs provide growth data near the proposed levels. A result would help compare 90 pairs of lists. We would still need to check exposure in airways and whether cells from people with COPD can clear mucus better.</p>
    <p>We also tried different estimates of how much drug binds to blood proteins for 247 medicines. That changed which gene tests we could use for 34 drugs. None passed both checks. No test here measured lung repair, breathing or daily activity.</p>
    <p><a href="free-drug.csv">Download the 85 gaps</a> · <a href="{repo}README.md">Which estimates changed?</a> · <a href="{repo}EVIDENCE.md">Study reports</a> · <a href="{repo}plans.csv">Lab plans</a></p>
  </details>
"""

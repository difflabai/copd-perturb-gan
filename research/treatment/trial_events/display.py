"""Show comparable participant counts and their limits on the research page."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALT = "People with a serious COPD flare-up. Pilot, 7 of 54 on losartan versus 18 of 52 on placebo. Larger trial, 6 of 108 versus 15 of 112. The larger trial’s interval includes no difference."
EXAMPLES = [
    ["NCT00720226", "Pilot · 1 year", "COPD exacerbation", 7, 54, 18, 52],
    [
        "NCT02696564",
        "Larger trial · up to 48 weeks",
        "COPD Exacerbation",
        6,
        108,
        15,
        112,
    ],
]


def rows(f):
    with (HERE / f).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def verify():
    summary = next(r for r in rows("coverage.csv") if r["subset"] == "missing")
    if [
        int(summary[k]) for k in ("medicines", "serious", "current", "added", "either")
    ] != [359, 167, 36, 24, 37]:
        raise ValueError("Update coverage")
    source = rows("results.csv")
    data = []
    for n, heading, term, a, u, b, v in EXAMPLES:
        (r,) = [
            r
            for r in source
            if r["trial"] == n
            and r["endpoint"] == "serious term"
            and r["term"] == term
            and r["status"] == "compared"
        ]
        if [
            int(r[t])
            for t in ("drug_affected", "drug_n", "placebo_affected", "placebo_n")
        ] != [a, u, b, v]:
            raise ValueError("Check the example against the registry")
        data.append((heading, a, u, b, v))
    return data


def svg():
    out = [
        f"""<svg xmlns="http://www.w3.org/2000/svg" width="428" height="361" viewBox="0 0 428 361" role="img" aria-labelledby="t d">
<title id="t">People with a serious flare-up</title><desc id="d">{ALT}</desc>
<rect width="428" height="361" rx="14" fill="#f5f7f4"/>
<g fill="#183638" font-size="17" font-family="system-ui,sans-serif">
<text x="19" y="34" font-weight="700" font-size="22">People with a serious flare-up</text>"""
    ]
    for i, (heading, a, n, b, m) in enumerate(verify()):
        y = 70 + 121 * i
        out.append(f'<text x="20" y="{y}" font-weight="700">{heading}</text>')
        for j, (arm, x, total, colour) in enumerate(
            [("Losartan", a, n, "#14635f"), ("Placebo", b, m, "#654d83")]
        ):
            yy = y + 33 + 33 * j
            pct = 100 * x / total
            width = 142 * pct / 40
            out.append(
                f'<text x="20" y="{yy}">{arm}</text><rect x="128" y="{yy - 14}" width="{width:.3f}" height="16" fill="{colour}" rx="1.5"/>'
            )
            out.append(
                f'<text x="402" y="{yy}" text-anchor="end" font-size="16">{x}/{total} ({pct:.1f}%)</text>'
            )
        out.append(
            f'<line x1="128" y1="{y + 16}" x2="128" y2="{y + 72}" stroke="#59716c"/>'
        )
    out.append("""<path d="M20 163H408M20 284H408" stroke="#bccfc7"/><text x="20" y="314">The larger trial still leaves room for no</text><text x="20" y="338">benefit. The scans found no slowing.</text></g>
</svg>""")
    return "\n".join(out) + "\n"


def note(key):
    if key != "CHEMBL191":
        return ""
    return '<span class="human-note"><a href="#trial-events">Losartan and serious flare-ups in two trials</a></span>'


def section(url):
    repo = url + "/blob/main/research/treatment/trial_events/"
    return f"""
  <details id="trial-events">
    <summary>Did fewer people have a serious flare-up?</summary>
    <p><strong>Losartan is worth another look for serious flare-ups.</strong> Two trials reported fewer people with one on losartan. The larger trial leaves room for no benefit and found no slowing of emphysema. We wouldn’t change treatment on this evidence.</p>
    <figure style="margin:1rem 0"><a href="trial-events.svg"><img src="trial-events.svg" alt="{ALT}" width="428" height="361" style="height:auto;width:100%;max-width:31rem"></a><figcaption>Both trials listed a COPD flare-up under serious events. The smaller study followed people for a year. The larger study followed them for up to 48 weeks.</figcaption></figure>
    <p>In the larger trial, 6 of 108 people on losartan and 15 of 112 on placebo had a flare-up listed as serious. The study’s own count of people hospitalized with a flare-up was 7 of 106 and 15 of 112. The counts overlap. The authors found no clear reduction in hospitalizations.</p>
    <p>The next useful check is whether another trial finds fewer hospital admissions for flare-ups. Low blood pressure limited the dose for some people. The lung scans give us no reason to pursue losartan to slow emphysema.</p>
    <p><strong>What did we add?</strong> Of 359 medicines missing lab data, 167 had a comparison of serious events of any kind. 36 had a COPD, emphysema or flare-up report. Including earlier results takes the count from 13 to 37. These reports cannot tell us whether a drug works.</p>
    <p><a href="{repo}README.md">Read the comparison</a> · <a href="trial-events.csv">Look up all 529 medicines</a> · <a href="{repo}results.csv">Trial counts and intervals</a> · <a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC9799269/">Larger trial, Table 3</a></p>
  </details>
"""

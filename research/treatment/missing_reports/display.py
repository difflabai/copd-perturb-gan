"""Separate a change in one measurement from benefit in daily life."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALT = "No clear airflow benefit. The four- and six-week confidence intervals include zero. The twelve-week paper gives rounded group means."
ROWS = [
    ["4 weeks", "−0.05 L", "−0.20 to +0.05 L"],
    ["6 weeks", "0.00 L", "−0.07 to +0.05 L"],
    ["12 weeks", "No clear change", "Rounded group means"],
]
COUNTS = [1534, 220, 76, 119, 14, 7, 3, 78, 79, 11, 6, 1]


def read(f):
    with (HERE / (f + ".csv")).open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


def verify():
    trials = read("trials")
    links = read("links")
    a = {r["group"]: r for r in read("coverage")}
    actual = [
        len(read("directory")),
        len({r["trial"] for r in read("matches")}),
        len({r["trial"] for r in links}),
        len({r["pmid"] for r in links}),
        len(trials),
        sum(int(r["used"]) for r in trials),
        *(int(a["ALL"][k]) for k in ("comparison", "prior_main", "after_main")),
        int(a["PLANNED"]["medicines"]),
        int(a["DISPUTED"]["medicines"]),
        sum(int(r["used"]) for r in trials if r["source_linked"] == "0"),
    ]
    if actual != COUNTS or int(a["PLANNED"]["comparison"]):
        raise ValueError(actual)


def svg():
    verify()
    body = []
    for i, (q, value, note) in enumerate(ROWS):
        y = 76 + 62 * i
        body.append(
            f'<path d="M20 {y - 27}H408" stroke="#b8c9c6"/><text x="20" y="{y}" font-weight="600">{q}</text><text x="408" y="{y}" font-weight="700" text-anchor="end">{value}</text><text x="408" y="{y + 22}" text-anchor="end" font-size="16" fill="#394f5a">{note}</text>'
        )
    rows = "".join(body)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="428" height="304" viewBox="0 0 428 304" role="img" aria-labelledby="t d">
<title id="t">Simvastatin and airflow</title><desc id="d">{ALT}</desc>
<rect width="428" height="304" rx="14" fill="#f5f7f4"/>
<g fill="#183638" font-size="19" font-family="system-ui,sans-serif">
<text x="20" y="33" font-size="22" font-weight="700">Simvastatin and airflow</text>
{rows}
<path d="M20 236H408" stroke="#b8c9c6"/>
<g font-size="17"><text x="20" y="263">Air blown out in one second (FEV1)</text><text x="20" y="286">Drug minus placebo, with 95% intervals</text></g>
</g></svg>
"""


def section(url):
    repo = url + "/blob/main/research/treatment/missing_reports/"
    return f"""
  <details id="missing-reports">
    <summary>Did simvastatin help people breathe?</summary>
    <p><strong>Three short trials found no clear airflow benefit from simvastatin.</strong> People reported fewer symptoms in one four-week study. We need a second study that asks about symptoms directly.</p>
    <p>ParticleGAN’s second list included simvastatin. We matched three trials in people with COPD to papers even though the registry had no results tables. Each measured how much air people could blow out in one second.</p>
    <figure style="margin:1rem 0"><a href="missing-reports.svg"><img src="missing-reports.svg" alt="{ALT}" width="428" height="304" style="height:auto;width:100%;max-width:31rem"></a><figcaption>In the four-week trial, 21 people finished both treatments. They rated COPD symptoms and their impact 3.2 points lower on simvastatin than on placebo. The study set out to measure inflammation. This extra result could be a chance finding.</figcaption></figure>
    <p>These trials cannot tell us whether lung damage healed. The larger STATCOPE study found no clear reduction in flare-ups. Of 11 drugs awaiting a lab check, none gained a comparison here.</p>
    <p>We checked 14 trial records without results tables. Published reports gave us 7 usable comparisons. None fills a gap in the lab data.</p>
    <p><a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC4631035/">Study report</a> · <a href="https://pubmed.ncbi.nlm.nih.gov/24836125/">Larger study</a> · <a href="{repo}README.md">How we checked</a> · <a href="missing-reports.csv">All 14 decisions</a> · <a href="{repo}coverage.csv">Model lists</a></p>
  </details>
"""

"""Display multiple nominal amounts and their single shared control."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALT = "Baricitinib for lupus. People with a serious event, 5 of 105 on placebo, 11 of 105 at 2 mg and 10 of 104 at 4 mg."
EXAMPLES = [
    [
        "NCT02708095",
        "Lupus trial · up to 32 weeks",
        "serious total",
        "",
        ["Placebo", "2 mg", "4 mg"],
        [5, 11, 10],
        [105, 105, 104],
    ]
]


def table(f):
    with (HERE / f).open(encoding="utf-8", newline="") as h:
        return list(csv.DictReader(h))


def check():
    z = next(t for t in table("coverage.csv") if t["panel"] == "missing")
    if [
        int(z[k]) for k in ["n", "any_total", "gain_total", "either_total", "all_terms"]
    ] != [359, 43, 5, 172, 41]:
        raise ValueError("Check the new counts")
    groups = table("arms.csv")
    data = table("counts.csv")
    for n, label, kind, term, levels, counts, totals in EXAMPLES:
        g = [r for r in groups if r["trial"] == n]
        values = [
            r
            for r in data
            if r["trial"] == n and r["endpoint"] == kind and r["term"] == term
        ]
        assert [v["group"] for v in values] == [r["group"] for r in g]
        assert [int(v["affected"]) for v in values] == counts and [
            int(v["at_risk"]) for v in values
        ] == totals
        assert ["Placebo" if not r["mg"] else r["mg"] + " mg" for r in g] == levels


def svg():
    check()
    out = [
        f"""<svg xmlns="http://www.w3.org/2000/svg" width="428" height="269" viewBox="0 0 428 269" role="img" aria-labelledby="t d">
<title id="t">Baricitinib in people with lupus</title><desc id="d">{ALT}</desc>
<rect width="428" height="269" rx="14" fill="#f5f7f4"/>
<g fill="#183638" font-size="17" font-family="system-ui,sans-serif">
<text x="20" y="34" font-weight="700" font-size="22">People with a serious event</text>"""
    ]
    for i, (_, label, _, _, arms, counts, totals) in enumerate(EXAMPLES):
        y = 70 + i * 158
        out.append(f'<text x="20" y="{y}" font-weight="700">{label}</text>')
        for j, (arm, x, n) in enumerate(zip(arms, counts, totals)):
            yy = y + 34 + j * 34
            pct = 100 * x / n
            w = 155 * pct / 12
            colour = "#195f5a" if j else "#654d83"
            out.append(
                f'<text x="20" y="{yy}">{arm}</text><rect x="112" y="{yy - 14}" width="{w:.3f}" height="16" fill="{colour}" rx="1.5"/>'
            )
            out.append(
                f'<text x="404" y="{yy}" text-anchor="end" font-size="16">{x} of {n} ({pct:.1f}%)</text>'
            )
        out.append(
            f'<line x1="112" x2="112" y1="{y + 17}" y2="{y + 107}" stroke="#59716c"/><path d="M20 {y + 121}H406" stroke="#a7c0b6"/>'
        )
    out.append("""<text x="20" y="226">The two doses gave similar results.</text>
<text x="20" y="250">We can’t tell what happens in COPD.</text></g></svg>""")
    return "\n".join(out) + "\n"


def note(key):
    if key != "CHEMBL2105759":
        return ""
    return '<span class="human-note"><a href="#shared-placebo">What the baricitinib trial measured</a></span>'


def section(url):
    repo = url + "/blob/main/research/treatment/shared_placebo/"
    return f"""
  <details id="shared-placebo">
    <summary>What did two baricitinib doses tell us about risk?</summary>
    <p><strong>We found safety comparisons for five more medicines.</strong> Baricitinib was on our list for lung cell tests. In a lupus trial, about 10 in 100 people at either dose had a serious event, compared with 5 in 100 on placebo.</p>
    <figure style="margin:1rem 0"><a href="shared-placebo.svg"><img src="shared-placebo.svg" alt="{ALT}" width="428" height="269" style="height:auto;width:100%;max-width:31rem"></a><figcaption>The two drug groups had similar results. Either comparison with placebo could reflect chance. These people had lupus. We still need evidence for COPD.</figcaption></figure>
    <p>A serious event affected 11 people at 2 mg and 10 at 4 mg. The two groups shared the same 105 people assigned placebo. We counted them once. A serious event can come from illness or treatment.</p>
    <p>We would keep the lung lab question separate. There are growth readings at two lower drug levels. We still need the gene readings and a test of airway function. These safety results cannot establish that baricitinib helps people breathe.</p>
    <p>We checked studies with several drug amounts and one placebo group. This took us from 167 to 172 of the 359 incomplete medicines with overall serious event counts we could compare. We now have a COPD, emphysema or flare-up report for 41. The missing lab results stay open.</p>
    <p><a href="{repo}README.md">Check the differences</a> · <a href="shared-placebo.csv">All 529 medicines</a> · <a href="{repo}results.csv">Every comparison</a> · <a href="https://pubmed.ncbi.nlm.nih.gov/30043749/">Lupus trial</a></p>
  </details>
"""

"""Show the number of observed readings and keep the denominators explicit."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALT = "No readings met the target for melatonin in seven tests or tirbanibulin in four. Each had at least two plates at each level."
EXAMPLES = [["Melatonin", "CHEMBL45", 7, 0], ["Tirbanibulin", "CHEMBL571546", 4, 0]]


def table(f):
    with (HERE / f).open(encoding="utf-8", newline="") as h:
        return list(csv.DictReader(h))


def check():
    s = table("screen.csv")
    if (
        len(s) != 128
        or sum(t["status"] == "Screened" for t in s) != 99
        or len(table("medicines.csv")) != 47
    ):
        raise ValueError("Check coverage")
    p = table("plates.csv")
    for i, (_, k, den, num) in enumerate(EXAMPLES):
        if k == "CHEMBL1140" and i == 0:
            (z,) = table("visits.csv")
            assert (den, num) == (int(z["csf_available"]), int(z["csf_measurable"]))
            continue
        a = [r for r in p if r["key"] == k]
        if EXAMPLES[0][0] == "Higher level":
            levels = sorted({float(r["level"]) for r in a}, reverse=True)
            assert len(levels) == 2
            a = [r for r in a if float(r["level"]) == levels[i]]
        assert len(a) == den
        assert (
            sum(int(r["hit"]) for r in a)
            == sum(int(r["particle_hit"]) for r in a)
            == num
        )


def svg():
    check()
    out = [
        f"""<svg xmlns="http://www.w3.org/2000/svg" width="428" height="245" viewBox="0 0 428 245" role="img" aria-labelledby="t d">
<title id="t">Two drugs, 11 readings, no matches</title><desc id="d">{ALT}</desc>
<rect width="428" height="245" rx="14" fill="#f5f7f4"/>
<g fill="#183638" font-size="17" font-family="system-ui,sans-serif">
<text x="19" y="35" font-weight="700" font-size="21">Two drugs, 11 readings, no matches</text>"""
    ]
    for i, (label, _, n, hits) in enumerate(EXAMPLES):
        y = 74 + i * 76
        out.append(
            f'<text x="20" y="{y}" font-weight="600">{label}</text><text x="407" y="{y}" font-weight="700" text-anchor="end">{hits} of {n}</text>'
        )
        for j in range(n):
            fill = "#12675e" if j < hits else "#ffffff"
            edge = "#12675e" if j < hits else "#728080"
            out.append(
                f'<circle cx="{28 + 20 * j}" cy="{y + 24}" r="7" fill="{fill}" stroke="{edge}" stroke-width="2"/>'
            )
    out.append(
        """<path d="M20 203H407" stroke="#cad7d4"/><text x="20" y="229" font-size="16">Each empty circle is a missed gene target.</text></g></svg>"""
    )
    return "\n".join(out) + "\n"


def note(key):
    if key != "CHEMBL45":
        return ""
    return '<span class="human-note"><a href="#other-routes">How the additional melatonin levels did</a></span>'


def section(url):
    repo = url + "/blob/main/research/treatment/other_routes/"
    return f"""
  <details id="other-routes">
    <summary>Did different forms give us two more comparisons?</summary>
    <p><strong>We could check melatonin and tirbanibulin at two levels.</strong> Neither met the gene target in lung cells. The blood estimates came from other uses, including an experimental cancer treatment.</p>
    <figure style="margin:1rem 0"><a href="other-routes.svg"><img src="other-routes.svg" alt="{ALT}" width="428" height="245" style="height:auto;width:100%;max-width:31rem"></a><figcaption>Each circle is one drug level on a lab plate. The same lab reading can be relevant to several groups of people. We counted it once.</figcaption></figure>
    <p>The earlier blood estimates left no usable levels. We found higher levels in studies of melatonin given through a vein or a feeding tube and tirbanibulin taken by mouth. Those studies tell us what researchers measured. They don’t show that people with COPD could safely maintain those levels.</p>
    <p>In a separate check, both doxapram readings missed. Each level had just one plate. We still need an improvement in airway function with tolerable harms before pursuing a drug for breathing or everyday activity.</p>
    <p>We found 128 alternate records for 47 medicines and could compare the units on 99. Even allowing the full amount in blood to count as active drug, only 17 had two levels in the individual lab records. None matched the gene target at both levels.</p>
    <p><a href="{repo}README.md">How we checked</a> · <a href="other-routes.csv">All 47 medicines</a> · <a href="{repo}plates.csv">Plate results</a> · <a href="{repo}groups.csv">Human groups and sources</a> · <a href="{repo}pairs.csv">Each pair</a></p>
  </details>
"""

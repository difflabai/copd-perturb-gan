"""Show what can be deferred if an existing pair stays fixed."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALT = "Of 930 plate readings needed for full coverage, 68 could be put on hold and 862 remain. This applies only if we keep the same drug levels."


def counts():
    with (HERE / "lookup.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    n = sum(int(float(r["Readings for complete coverage"] or 0)) for r in rows)
    put = sum(int(float(r["Readings to put on hold"])) for r in rows)
    affected = sum(float(r["Readings to put on hold"]) > 0 for r in rows)
    if (len(rows), n, put, affected) != (359, 930, 68, 40):
        raise ValueError("Check the open pairs")
    return n, put


def svg():
    n, put = counts()
    width = 380 * put / n
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="428" height="245" viewBox="0 0 428 245" role="img" aria-labelledby="t d">
<title id="t">How many readings could wait?</title><desc id="d">{ALT}</desc>
<rect width="428" height="245" rx="14" fill="#f5f7f4"/>
<g fill="#183638" font-size="18" font-family="system-ui,sans-serif">
<text x="22" y="34" font-weight="700" font-size="22">How many readings could wait?</text>
<text x="23" y="70">{n} needed for a complete record</text>
<rect x="23" y="86" width="380" height="23" rx="2" fill="#246463"/>
<rect x="23" y="86" width="{width:.3f}" height="23" fill="#ce832f"/>
<rect x="23" y="130" width="16" height="16" fill="#ce832f"/>
<text x="53" y="145" font-weight="700">{put} could wait</text>
<rect x="23" y="164" width="16" height="16" fill="#246463"/>
<text x="53" y="179" font-weight="700">{n - put} still needed</text>
<text x="23" y="211" font-size="16">Each reading tests one drug level on one</text>
<text x="23" y="231" font-size="16">plate. A different level starts a new test.</text></g>
</svg>
"""


def note(key):
    if key != "CHEMBL554":
        return ""
    return '<span class="human-note"><a href="#split-studies">The extra lapatinib measurement didn’t rescue the pair.</a></span>'


def section(url):
    repo = url + "/blob/main/research/treatment/split_studies/"
    return f"""
  <details id="split-studies">
    <summary>Which missing tests could wait?</summary>
    <p><strong>We can put 68 readings on hold.</strong> For 40 medicines, a repeated miss at one level means that measuring the other level can’t make that pair pass.</p>
    <p>Both drug levels have to work. At one of them, every plate missed the target by both ways we measured gene activity. We required at least two plates. A different pair might give a different answer.</p>
    <figure style="margin:1rem 0"><a href="split-studies.svg"><img src="split-studies.svg" alt="{ALT}" width="428" height="245" style="height:auto;width:100%;max-width:31rem"></a><figcaption>These counts cover 271 of 359 incomplete medicines. The rest still need a blood estimate or a check of the drug form.</figcaption></figure>
    <p>Lapatinib missed on both lung plates at 0.04 µM. A different lab supplied the lower level. The two plates disagreed there. Filling the gap gave us no reason to pursue that pair.</p>
    <p>At levels within the blood estimate, none of 53 medicines with enough plates had two positives to go with two misses at the same level. At higher levels that happened for 13 medicines. A new experiment could still disagree.</p>
    <p>All 11 <a href="#blood-fit">planned follow-ups</a> use different levels and stay on the list. We found no new evidence of benefit for breathing or lung function.</p>
    <p><a href="split-studies.csv">Check all 359 medicines</a> · <a href="{repo}README.md">Read the comparison</a> · <a href="{repo}replay.csv">See the repeat checks</a></p>
  </details>
"""

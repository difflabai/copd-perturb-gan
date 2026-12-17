"""Count each pair once across exact and exposure-matched comparisons."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
COUNTS = [766, 285, 1051]
ALT = "We could compare 766 pairs at the same concentration and 285 additional pairs at similar fractions of each drug’s estimated peak, for 1051 distinct pairs."


def verify():
    with (HERE / "panels.csv").open(encoding="utf-8", newline="") as f:
        t = {
            r["scope"]: int(r["eligible"])
            for r in csv.DictReader(f)
            if r["panel"] == "All"
        }
    if [t["Exact"], t["New"], t["Exact"] + t["New"]] != COUNTS or t["Primary"] != 627:
        raise ValueError("Counts changed")


def svg():
    verify()
    old, new, total = COUNTS
    split = round(386 * old / total, 1)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="428" height="234" viewBox="0 0 428 234" role="img" aria-labelledby="t d">
<title id="t">How many pairs can we check?</title><desc id="d">{ALT}</desc>
<rect width="428" height="234" rx="14" fill="#f5f7f4"/>
<g fill="#183638" font-size="17" font-family="system-ui,sans-serif">
<text x="20" y="35" font-size="22" font-weight="700">How many pairs can we check?</text>
<path d="M21 68h{split}" stroke="#516d7c" stroke-width="24"/><path d="M{21 + split} 68H407" stroke="#167466" stroke-width="24"/>
<rect x="21" y="103" width="14" height="14" rx="3" fill="#516d7c"/><text x="46" y="116">At the same concentration</text><text x="407" y="116" text-anchor="end">{old:,}</text>
<rect x="21" y="141" width="14" height="14" rx="3" fill="#167466"/><text x="46" y="154">Extra pairs using blood levels</text><text x="407" y="154" text-anchor="end" font-weight="700" fill="#12675e">+{new:,}</text>
<path d="M21 177H407" stroke="#c0cecb"/><text x="21" y="209" font-size="20" font-weight="700">Distinct pairs</text><text x="407" y="209" text-anchor="end" font-size="22" font-weight="700">{total:,}</text>
</g></svg>
"""


def section(url):
    repo = url + "/blob/main/research/treatment/blood_bands/"
    return f"""
  <details id="blood-bands">
    <summary>What could we compare within blood estimates?</summary>
    <p><strong>We could compare 285 more drug pairs.</strong> In the 72 new pairs with the biggest differences, neither drug met the gene target on the repeat test. No new lead for breathing or lung function.</p>
    <p>One drug might reach a much lower level in blood than another. We compared measured gene changes at similar fractions of each drug’s estimated peak. Then we checked whether the drug with the higher gene score came out ahead again.</p>
    <figure style="margin:1rem 0"><a href="blood-bands.svg"><img src="blood-bands.svg" alt="{ALT}" width="428" height="234" style="height:auto;width:100%;max-width:31rem"></a><figcaption>Each pair counts once, even if we could compare it both ways. One drug can appear in many pairs. The measurements come from lab cells.</figcaption></figure>
    <p>We matched 37 medicines in 627 pairs. The order held up in 65% of the clearest new comparisons. Drug-free samples sometimes looked just as consistent.</p><p>Belinostat reached the gene target once in our wider growth check. It missed on the other plate at the same level. No medicine repeated the gene change at two levels.</p><p>Removing pairs with a growth warning in any of the additional screens left 178 new comparisons. The clearest 45 got the order right 64% of the time. Neither drug met the target in any of those 45 repeats.</p>
    <p><a href="{repo}README.md">Read the results</a> · <a href="blood-bands.csv">Look up a pair</a> · <a href="{repo}levels.csv">Gene readings</a> · <a href="{repo}growth_sources.csv">Growth checks</a></p>
  </details>
"""

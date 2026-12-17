"""A compact test of separate readings against the hidden shared plate."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALT = "Separate readings got 57% right at 10 µM, 58% at lower levels and 59% within both blood estimates with adequate growth. A guess averages 50%."
CAPTION = "Each row gives every drug equal weight. The last row can include either level. Different groups of drugs qualified for each row."


def rows():
    with (HERE / "agreement.csv").open(encoding="utf8", newline="") as h:
        a = {
            r["scope"]: r
            for r in csv.DictReader(h)
            if r["outcome"] == "original" and r["method"] == "Raw"
        }
    out = [
        (int(a[k]["drugs"]), round(float(a[k]["correct"]) * 100))
        for k in ("10", "lower", "growth in blood")
    ]
    if out != list(zip([425, 218, 39], [57, 58, 59])):
        raise ValueError("Report mismatch")
    return out


def svg():
    out = [
        f"""<svg xmlns="http://www.w3.org/2000/svg" width="428" height="296" viewBox="0 0 428 296" role="img" aria-labelledby="t d">
<title id="t">How often did we get the order right?</title><desc id="d">{ALT}</desc>
<rect width="428" height="296" rx="14" fill="#f5f7f4"/>
<g fill="#183638" font-size="17" font-family="system-ui,sans-serif">
<text x="20" y="34" font-weight="700" font-size="20">How often did we get the order right?</text>"""
    ]
    for i, ((n, score), label) in enumerate(
        zip(rows(), ["High level", "Lower levels", "Blood and growth checks"])
    ):
        y = 70 + i * 68
        out.append(
            f'<text x="20" y="{y}" font-weight="600">{label} · {n} drugs</text><text text-anchor="end" x="408" y="{y}" font-weight="700">{score}%</text><rect x="20" y="{y + 11}" width="388" height="14" rx="4" fill="#d7e2df"/><rect x="20" y="{y + 11}" width="{3.88 * score:.2f}" height="14" rx="4" fill="#196b64"/><path d="M214 {y + 6}v24" stroke="#172c31" stroke-width="3"/>'
        )
    out.append(
        '<text x="20" y="270" font-size="15">0%</text><text text-anchor="middle" x="214" y="270" font-weight="600">50% by chance</text><text x="408" y="270" font-size="15" text-anchor="end">100%</text></g></svg>'
    )
    return "\n".join(out) + "\n"


def section(url):
    repo = url + "/blob/main/research/treatment/plate_references/"
    return f"""
  <details id="plate-references">
    <summary>Can we compare drugs tested separately?</summary>
    <p><strong>Keep the side-by-side tests.</strong> Separate readings got the order right 59% of the time when both drugs fit our blood estimates and growth checks. With just 39 drugs, that could be luck.</p>
    <p>We hid a lab test where two medicines were measured together. We used a separate test for each at the same concentration to guess which moved gene activity further in the direction we wanted. Then we checked the hidden result.</p>
    <figure style="margin:1rem 0"><a href="plate-references.svg"><img src="plate-references.svg" alt="{ALT}" width="428" height="296" style="height:auto;width:100%;max-width:31rem"></a><figcaption>{CAPTION}</figcaption></figure>
    <p>We found 382 pairs we could try to compare this way, involving just 47 medicines. Counting every pair as fresh evidence would make us look much more certain than we are.</p>
    <p>At the high level the two ParticleGAN runs got 56% and 57% right. A simpler model got 58%. When the drugs changed positions on the plates, the simpler model gained about two percentage points. The gain was uncertain when we allowed every plate to influence the result.</p>
    <p>Keep the missing lung cell readings on the list. The order of two gene scores can’t tell us whether either drug helps people breathe or stay active.</p>
    <p><a href="{repo}README.md">How we checked</a> · <a href="plate-references.csv">Compare the methods</a> · <a href="{repo}reach.csv">Count the possible pairs</a> · <a href="{repo}ranges.csv">Check uncertainty</a></p>
  </details>
"""

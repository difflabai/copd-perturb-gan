"""One ledger of what repeated, with denominators for the missing follow-ups."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALT = "Out of 1,277 compounds, 13 had high growth readings in both donors and 7 of those repeated. Of 6 tested for cluster size, 3 gave larger clusters."


def read(file):
    with (HERE / file).open(newline="", encoding="utf8") as f:
        return list(csv.DictReader(f))


def verify():
    t = read("paired.csv")
    early = [r for r in t if r["both"] == "True"]
    repeated = [r for r in early if r["repurchase_increased_growth"] == "1"]
    tested = [r for r in repeated if r["increased_bronchosphere_area"]]
    winners = {r["entry"] for r in tested if r["increased_bronchosphere_area"] == "1"}
    if [len(t), len(early), len(repeated), len(tested)] != [
        1277,
        13,
        7,
        6,
    ] or winners != {"Luteolin", "Abacavir Sulfate", "Leflunomide"}:
        raise ValueError("Changed donor outcomes")
    v = {(r["first"], r["rule"]): r for r in read("options.csv")}
    for a, n, c in [("donor1", 125, 56), ("donor2a", 121, 55)]:
        r = v[(a, "one SD")]
        if [
            int(r[k])
            for k in ["second_tests", "retained_hits", "known_low", "low_in_any"]
        ] != [n, 13, c, 57]:
            raise ValueError("Changed replay")


def svg():
    verify()
    paths = []
    for y, label, n, total in [
        (92, "High in both donors", 13, 13),
        (169, "Repeated with fresh material", 7, 13),
        (246, "Larger cell clusters", 3, 6),
    ]:
        width = 374 / total
        bars = "".join(
            f'<rect x="{k * width:.2f}" y="11" width="{width - 4:.2f}" height="14" rx="3" fill="{"#0f6258" if k < n else "#d8e5e3"}"/>'
            for k in range(total)
        )
        value = str(n) if y == 92 else f"{n} of {total}"
        paths.append(
            f'<g transform="translate(26,{y})"><text font-size="17" font-weight="600">{label}</text><text x="369" font-size="19" text-anchor="end" font-weight="700">{value}</text>{bars}</g>'
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 428 326" width="428" height="326" role="img" aria-labelledby="title desc">
<title id="title">Which airway results repeated?</title>
<desc id="desc">{ALT}</desc>
<rect width="428" height="326" rx="15" fill="#f2f7f6"/>
<g font-family="Arial, sans-serif" fill="#163438">
<text x="24" y="34" font-weight="700" font-size="22">Which airway results repeated?</text>
<text x="25" y="58" font-size="16" fill="#40565c">We checked all 1,277 entries in the lab study.</text>
{"".join(paths)}
<text x="25" y="302" fill="#40565c" font-size="15">Only six of the seven had a cluster-size result.</text>
</g></svg>
"""


def section(url):
    link = url + "/blob/main/research/treatment/second_donor/"
    return f"""
  <details id="second-donor">
    <summary>Which airway signals held up?</summary>
    <p><strong>All three of the strongest signals failed on retest.</strong> We checked all 1,277 entries by name. This recovered five signals that our earlier model comparison left out.</p>
    <figure style="margin:1rem 0"><a href="second-donor.svg"><img src="second-donor.svg" alt="{ALT}" width="428" height="326" style="height:auto;width:100%;max-width:31rem"></a><figcaption>Abacavir, leflunomide and luteolin produced larger clusters. Only luteolin also had a reported increase in colony formation. We still need evidence that airways work better.</figcaption></figure>
    <p><strong>Could a model pick better?</strong> For 817 compounds we had both readings and gene data. We let each method pick five. All five chosen from the first reading were high in the other donor. The ParticleGAN and CellGemma combination found zero. Mixing it equally with the first reading also found zero. <a href="{link}MODELS.md">See the comparison</a>.</p>
    <p><strong>Can we spend less on repeats?</strong> After seeing the results, we tried repeating only the 125 readings more than one standard deviation from average. That saved 1,152 second readings and kept all 13 growth signals. We still spotted 56 of 57 low readings that could indicate harm.</p>
    <p>Reversing the donor order gave 121 repeats and caught 55 warnings. This shortcut still needs testing with new donors. A larger cell cluster cannot tell us whether breathing improves.</p>
    <p><a href="{link}README.md">How we counted</a> · <a href="second-donor.csv">All 15 early signals</a> · <a href="{link}EXPOSURE.md">Could the drug reach these levels?</a> · <a href="{link}REPLAY.md">Check our work</a></p>
  </details>
"""

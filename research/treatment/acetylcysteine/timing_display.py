"""What a reported episode count can rule out, conditional on matching dates."""

import csv
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALT = "The main counts allow 3.9 to 16.6 fewer repeat moderate attacks per 100 people with acetylcysteine. The conflicting subtotal allows 1.7 to 14.5 fewer. Allowing a five-day difference between dates in the second calculation widens the range to include zero."


def read(f):
    with (HERE / f).open(newline="", encoding="utf8") as src:
        return list(csv.DictReader(src))


def values():
    ranges = {
        (r["source"], r["restriction"]): r
        for r in read("episode_ranges.csv")
        if r["endpoint"] == "treated"
    }
    out = []
    for src, numbers in [
        ("reported", (108, 136, 60, 91)),
        ("medication subtotal", (108, 136, 70, 101)),
    ]:
        r = ranges[src, "same date"]
        a, b, c, d = [
            int(r[x]) for x in ["placebo_min", "placebo_max", "NAC_min", "NAC_max"]
        ]
        if (a, b, c, d) != numbers:
            raise ValueError("Recheck the trial counts")
        lo = 100 * (a / 460 - d / 464)
        hi = 100 * (b / 460 - c / 464)
        if not (
            math.isclose(lo, -float(r["high_per100"]))
            and math.isclose(hi, -float(r["low_per100"]))
        ):
            raise ValueError("Inconsistent denominators")
        out.append((lo, hi))
    tips = {r["source"]: r for r in read("tipping.csv")}
    if (
        tips["reported"]["minimum_window"]
        or tips["medication subtotal"]["minimum_window"] != "5"
        or len(ranges) != 14
        or float(ranges["medication subtotal", "within 7 days"]["high_per100"]) <= 0
        or float(ranges["medication subtotal", "within 2 days"]["high_per100"]) >= 0
    ):
        raise ValueError("Review the timing assumptions")
    return out


def svg():
    rows = []
    for y, name, (lo, hi) in zip(
        (110, 193), ("Main count", "Other subtotal"), values(), strict=True
    ):
        left, right = 24 + 20 * lo, 24 + 20 * hi
        rows.append(f"""
<text x="24" y="{y - 24}" font-size="18">{name}</text>
<text x="424" y="{y - 24}" text-anchor="end" font-weight="700">{lo:.1f} to {hi:.1f} fewer</text>
<path d="M24 {y}H424" stroke="#d6e4df" stroke-width="5"/>
<path d="M{left:.2f} {y}H{right:.2f}" stroke="#007366" stroke-width="10" stroke-linecap="round"/>
<circle cx="{left:.2f}" cy="{y}" r="7" fill="#145045"/>
<circle cx="{right:.2f}" cy="{y}" r="7" fill="#145045"/>""")
    labels = "".join(
        f'<text x="{24 + v * 20}" y="225" text-anchor="middle">{v}</text>'
        for v in range(0, 21, 5)
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="448" height="334" viewBox="0 0 448 334" role="img" aria-labelledby="title desc">
<title id="title">Repeat moderate flare-ups per 100 people</title>
<desc id="desc">{ALT}</desc>
<rect width="448" height="334" rx="12" fill="#f4f7f5"/>
<g font-family="system-ui,sans-serif" font-size="19" fill="#163e38">
<text x="24" y="33" font-size="22" font-weight="700">Repeat moderate flare-ups</text>
<text x="24" y="57" font-size="17">Fewer with acetylcysteine per 100 people</text>
<path d="M24 99V151M24 183V205" stroke="#71827e" stroke-dasharray="3 4"/>
{"".join(rows)}
<g font-size="17" fill="#405d59">{labels}
<text x="224" y="249" text-anchor="middle">Fewer than with placebo</text></g>
<path d="M24 264H424" stroke="#bbceca"/>
<g font-size="17">
<text x="24" y="290">These ranges assume matching dates.</text>
<text x="24" y="314">Chance could also explain the difference.</text>
</g></g></svg>
"""


def section(url):
    return f"""
<section class="wrap priority" id="repeat-attacks">
  <div>
    <p class="eyebrow">Our next trial question</p>
    <h2>Could acetylcysteine prevent repeat flare-ups?</h2>
    <p><strong>Worth checking in another trial.</strong> We counted moderate attacks after a first treated flare-up. The acetylcysteine group had fewer of these in a two-year study. The trial found no clear benefit for total attacks or lung function.</p>
    <p>We’d focus on people with a previous attack who use daily inhalers. We still need direct evidence in that group. There was no clear drop in hospital admissions.</p>
    <p><a href="{url}/blob/main/research/treatment/acetylcysteine/CONDITIONAL.md">Our first-attack forecast</a> could use only the assigned treatment.</p>
    <p><a href="{url}/blob/main/research/treatment/acetylcysteine/TIMING.md">Check our calculation</a> · <a href="episode-ranges.csv">All ranges (CSV)</a> · <a href="https://www.nature.com/articles/s41467-024-51079-1">Trial report</a></p>
  </div>
  <figure>
    <a href="episode-ranges.svg"><img src="episode-ranges.svg" width="448" height="334" alt="{ALT}" style="width:100%;max-width:32rem;height:auto"></a>
    <figcaption>Two counts in the study differ by 10 attacks. We checked both for the same 924 people. If dates for one attack can differ by five days, the second count also allows no difference. One person can have several attacks.</figcaption>
  </figure>
</section>"""

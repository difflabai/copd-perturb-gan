"""How many other trials actually tested the medicines we want to check?"""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
COUNTS = [59, 24, 34, 1, 7, 11, 0]
ALT = "Of 59 trials, 24 matched the population, 34 involved other groups and 1 lacked a usable comparison. The matched studies included 7 medicines from the search and none of the 11 on the missing-test list."


def verify():
    with (HERE / "trials.csv").open(encoding="utf-8", newline="") as f:
        records = list(csv.DictReader(f))
    with (HERE / "medicines.csv").open(encoding="utf-8", newline="") as f:
        medicines = list(csv.DictReader(f))
    checked = [m for m in medicines if int(m["reviewed"])]
    wanted = [m for m in medicines if int(m["kept_plans"])]
    actual = [
        len({r["trial"] for r in records}),
        *(
            sum(r["coverage"] == x for r in records)
            for x in ("Reviewed", "Outside target", "Excluded")
        ),
        len(checked),
        len(wanted),
        sum(int(m["kept_plans"]) for m in checked),
    ]
    if actual != COUNTS or sum(actual[1:4]) != actual[0]:
        raise ValueError("Trial coverage changed")


def svg():
    verify()
    total, matched, other, rejected, _drugs, wanted, found = COUNTS
    a, b = round(386 * matched / total, 1), round(386 * (matched + other) / total, 1)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="428" height="284" viewBox="0 0 428 284" role="img" aria-labelledby="t d">
<title id="t">Which trials can we use?</title><desc id="d">{ALT}</desc>
<rect width="428" height="284" rx="14" fill="#f5f7f4"/>
<g fill="#183638" font-size="17" font-family="system-ui,sans-serif">
<text x="21" y="35" font-size="22" font-weight="700">{total} trials with another treatment</text>
<path d="M21 67h{a}" stroke="#116b5e" stroke-width="24"/><path d="M{21 + a} 67H{21 + b}" stroke="#526e84" stroke-width="24"/><path d="M{21 + b} 67H407" stroke="#a36436" stroke-width="24"/>
<rect x="21" y="101" width="14" height="14" rx="2" fill="#116b5e"/><text x="46" y="114">People with COPD</text><text x="407" y="114" text-anchor="end" font-weight="700">{matched}</text>
<rect x="21" y="136" width="14" height="14" rx="2" fill="#526e84"/><text x="46" y="149">Other patient groups</text><text x="407" y="149" text-anchor="end">{other}</text>
<rect x="21" y="171" width="14" height="14" rx="2" fill="#a36436"/><text x="46" y="184">No usable comparison</text><text x="407" y="184" text-anchor="end">{rejected}</text>
<path d="M21 207H407" stroke="#c0cecb"/>
<text x="21" y="235" font-size="16">Drugs on our missing-test list</text>
<text x="21" y="258" font-size="16">in the {matched} relevant trials</text>
<text x="407" y="252" font-size="25" font-weight="700" text-anchor="end">{found} of {wanted}</text>
</g></svg>
"""


def section(url):
    repo = url + "/blob/main/research/treatment/active_comparisons/"
    return f"""
  <details id="active-comparisons">
    <summary>What did the 24 COPD trials add?</summary>
    <p><strong>We recovered 24 COPD trials comparing treatments.</strong> Seven medicines from our search appeared. None of the 11 medicines awaiting a lab test was among them.</p>
    <p>We went back to trials we had set aside because people in the comparison group took a different drug. That lets us compare two options. It leaves open what would have happened without either.</p>
    <figure style="margin:1rem 0"><a href="active-comparisons.svg"><img src="active-comparisons.svg" alt="{ALT}" width="428" height="284" style="height:auto;width:100%;max-width:31rem"></a><figcaption>We counted each trial once. We checked who took part and which treatments they received.</figcaption></figure>
    <p>Fourteen trials measured airflow. The other ten covered symptoms, flare-ups or recovery. Only moxifloxacin gained its first comparison in the main trial search. It went head to head with a second antibiotic during a flare.</p>
    <p>Hospital admissions were easier to interpret than the lab scores. Over a year, 262 of 3,707 people on tiotropium and 336 of 3,669 on salmeterol went to hospital for a flare. That works out to about two fewer people per 100 on tiotropium. <a href="https://clinicaltrials.gov/study/NCT00563381?tab=results">Trial results</a> · <a href="https://pubmed.ncbi.nlm.nih.gov/21428765/">Study report</a></p>
    <p>The trial compared two existing inhalers in people with a smoking history and a recent flare. The five docetaxel trials were in lung cancer. They cannot tell us whether it helps COPD.</p>
    <p><a href="{repo}README.md">Compare the groups</a> · <a href="active-comparisons.csv">All trials</a> · <a href="{repo}medicines.csv">Check a drug</a> · <a href="{repo}serious.csv">Serious events</a></p>
  </details>
"""

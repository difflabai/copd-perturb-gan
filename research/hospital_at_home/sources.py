"""Recover clinical outcomes and mortality counts from the published trial tables."""

import argparse
import hashlib
import re
import subprocess
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from study import load, save

S3 = "https://pmc-oa-opendata.s3.amazonaws.com/"
REPRINT = "https://api.pageplace.de/preview/DT0400.9780192520777_A35486845/preview-9780192520777_A35486845.pdf"
DAVIES = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=11082090&retmode=xml"
DOCS = {
    "PMC4752621.1": "88fcd8ea52cb963f3120a5c573ed008b60e95870c59eaafc24b99cfb4a079dc0",
    "PMC6682392.1": "cd21cedcef399098659e6553fcbc54674415a768980ca238fe08b046b5f97449",
    "PMC6204956.1": "f0ff4b714009c2192708903a62aa0cabb57e0a11c96c5a974ff61999af9f9194",
}


def get(cache, name, url, digest=None):
    if cache:
        data = (cache / name).read_bytes()
    else:
        r = requests.get(url, timeout=60)
        r.raise_for_status()
        data = r.content
    if digest and hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Source changed: {name}")
    return data


def article(cache, ident):
    name = f"{ident}.xml"
    return BeautifulSoup(get(cache, name, S3 + ident + "/" + name, DOCS[ident]), "xml")


def rows(doc, ident):
    return [
        [
            " ".join(cell.get_text(" ", strip=True).split())
            for cell in tr.find_all(["td", "th"], recursive=False)
        ]
        for tr in doc.find("table-wrap", id=ident).find_all("tr")
    ]


def numbers(s):
    return [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", s.replace("−", "-"))]


def verify_development(cache):
    data = get(
        cache,
        "academic-deriv",
        REPRINT,
        "64cd46a6f438a7c821f909f2db155d4200409c70ff3b291e1cf3abfa86119621",
    )
    page = subprocess.check_output(
        ["pdftotext", "-f", "96", "-l", "96", "-layout", "-", "-"], input=data
    ).decode()
    table = page.split("Table 12.3")[1].split("*For inhospital mortality")[0]
    parsed = re.findall(
        r"^\s*([0-6])\s+(\d+)\s+(NA|\d+(?:\.\d+)?)\s+", table, re.MULTILINE
    )
    source = load("development")
    if [
        (int(s), int(n), float(v) if v != "NA" else None) for s, n, v in parsed
    ] != list(
        zip(
            source["score"],
            source["patients"],
            source["inhospital_mortality_percent"],
            strict=True,
        )
    ):
        raise ValueError("Published derivation table does not match")


def cohorts(cache):
    cases = {}
    for name, docid, tab in [
        ("uk", "PMC4752621.1", "THORAXJNL2015207775TB4"),
        ("jamshoro_icu", "PMC6682392.1", "TAB4"),
    ]:
        data = [
            row
            for row in rows(article(cache, docid), tab)
            if row[0] in list("0123456") and row[0]
        ]
        if [int(row[0]) for row in data] != list(range(7)):
            raise ValueError("Missing score")
        cases[name] = {
            "patients": [int(numbers(row[1])[0]) for row in data],
            "died": [int(numbers(row[2])[0]) for row in data],
        }
    return cases


def trial(cache):
    doc = article(cache, "PMC6204956.1")

    def getrow(tab, label):
        return next(row[1:] for row in rows(doc, tab) if row[0].startswith(label))

    def first(tab, label):
        return [int(numbers(s)[0]) for s in getrow(tab, label)[:2]]

    def outcomes(day):
        row = getrow("T6", f"CAT {day}-day")
        miss = [int(row[j]) for j in (2, 5)]
        pct = [float(row[j]) for j in (1, 4)]
        sizes = [n - m for n, m in zip([60, 58], miss, strict=True)]
        responders = []
        for n, p in zip(sizes, pct, strict=True):
            (count,) = [x for x in range(n + 1) if abs(100 * x / n - p) < 0.05000001]
            responders.append(count)
        return {"responders": responders, "assessed": sizes}

    supplement = "thoraxjnl-2017-211197supp004.pdf"
    data = get(
        cache,
        supplement,
        S3 + "PMC6204956.1/" + supplement,
        "d0f768e613330473862beadab414a258c0346b1ca194d732ba311cfcd7f8de3d",
    )
    supplemental_text = subprocess.check_output(
        ["pdftotext", "-layout", "-", "-"], input=data
    ).decode()
    if not re.search(r"CAT 90 day\s+-2\s+-1.5", supplemental_text):
        raise ValueError("CAT imputation sensitivity changed")
    costs = getrow("T7", "Health and formal social care")
    prose = " ".join(doc.get_text(" ", strip=True).split())
    for phrase in [
        "two patients returned to hospital for assessment",
        "One patient returned to hospital and stayed overnight",
        "342 visits for 57 episodes",
        "120 were randomised",
        "64 patients with a DECAF",
        "CI −2343 to 312",
    ]:
        if phrase not in prose:
            raise ValueError("Missing trial evidence: " + phrase)
    legacy = BeautifulSoup(get(cache, "efetch-d", DAVIES), "xml").find_all(
        "AbstractText"
    )
    abstract = " ".join(x.get_text(" ", strip=True) for x in legacy)
    for phrase in [
        "583 patients",
        "192 met the criteria",
        "42 refused",
        "100 were randomised to home care and 50 to hospital care",
        "37% of patients receiving home care and 34%",
        "9% versus 8%",
    ]:
        if phrase not in abstract:
            raise ValueError("Earlier trial abstract changed")
    return {
        "randomized": [62, 58],
        "analyzed": [60, 58],
        "hospital_home_delivered": 57,
        "score_one": first("T4", "DECAF score 1"),
        "deaths14": first("T5", "Death at 14"),
        "deaths90": first("T5", "Death at 90"),
        "readmitted90": first("T5", "Patients with one or more hospital readmissions"),
        "ed90": first("T5", "Patients with one or more A+E"),
        "acute_returns": [2, 1],
        "mean_sd_bed_days": {
            key: [numbers(s) for s in getrow("T5", label)]
            for key, label in [
                ("index", "Length of hospital stay (index admission), mean"),
                ("total", "Length of hospital stay at 90 days, mean"),
            ]
        },
        "cat": {str(day): outcomes(day) for day in [14, 90]},
        "cost": {
            "overall": [numbers(s)[0] for s in costs[:2]],
            "two_sided_bootstrap_ci": numbers(costs[3]),
            "bed": [numbers(s)[0] for s in getrow("T7", "Bed stay")[:2]],
            "home_visits_travel": [
                numbers(s)[0] for s in getrow("T7", "HAH visits and travel time")[:2]
            ],
            "prespecified_upper": 312,
            "margin": 150,
        },
        "davies": {
            "analyzed": [100, 50],
            "readmitted90": [37, 17],
            "deaths90": [9, 4],
            "screened": 583,
            "eligible": 192,
            "declined": 42,
        },
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    verify_development(a.cache)
    save("validation", cohorts(a.cache), a.write)
    save("trial", trial(a.cache), a.write)

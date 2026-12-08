"""Extract named treatment assignments and practical outcomes in the separate iTrain RCT."""

import argparse
import hashlib
import re
import xml.etree.ElementTree as ET
from math import sqrt
from pathlib import Path

import pandas as pd
import requests
from scipy.stats import norm
from trial import table

URL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC10111997.1/PMC10111997.1.xml"
SHA = "9e0c77cab4e9ccc043cc0d7a24567a1df189678db9a40a2de32b31762defe643"


def rows(xml, label):
    element = next(
        e for e in xml.iter("table-wrap") if e.findtext("label", "").strip() == label
    )
    return [
        [" ".join("".join(cell.itertext()).split()) for cell in tr]
        for tr in element.iter("tr")
    ]


def wilson(k, n):
    p = k / n
    z = norm.ppf(0.975)
    f = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / f
    spread = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / f
    return mid - spread, mid + spread


def extract(cache, write):
    cache.mkdir(exist_ok=True, parents=True)
    p = cache / "itrain.xml"
    if not p.exists():
        r = requests.get(URL, timeout=30)
        r.raise_for_status()
        if hashlib.sha256(r.content).hexdigest() != SHA:
            raise ValueError("Unexpected iTrain source")
        p.write_bytes(r.content)
    assert hashlib.sha256(p.read_bytes()).hexdigest() == SHA
    xml = ET.parse(p)
    events = rows(xml, "Table 2.")
    assert events[0][1:] == ["Telerehabilitation", "Unsupervised Training", "Control"]
    assert "combined" in events[1][0]
    counts = [int(x) for x in events[1][1:]]
    years = [float(x) for x in events[2][1:]]
    ratings = rows(xml, "Table 4.")
    good = next(
        r
        for r in ratings
        if r[0].startswith("PGIC") and "5" in r[0] and "<" not in r[0]
    )
    other = next(r for r in ratings if r[0] == "PGIC < 5")
    rated = [int(good[i].split()[0]) for i in (1, 3, 5)]
    measured = [
        x + int(other[i].split()[0]) for x, i in zip(rated, (1, 3, 5), strict=True)
    ]
    text = " ".join(" ".join(xml.getroot().itertext()).split())
    assert re.search(
        r"7.5% \(3/40 participants\), 10% \(4/40 participants\), and 5% \(2/40 participants\)",
        text,
    )
    d = pd.DataFrame(
        {
            "arm": events[0][1:],
            "randomized": [40] * 3,
            "hospital_and_ed_events": counts,
            "person_years": years,
            "events_per_person_year": [
                c / y for c, y in zip(counts, years, strict=True)
            ],
            "rated_global_change_6mo": measured,
            "favorable_global_change": rated,
            "deaths_2y": [3, 4, 2],
        }
    )
    table("itrain.csv", d, write)
    n1, n2 = measured[:2]
    k1, k2 = rated[:2]
    p1, p2 = k1 / n1, k2 / n2
    l1, u1 = wilson(k1, n1)
    l2, u2 = wilson(k2, n2)
    delta = p1 - p2
    contrast = {
        "risk_difference": delta,
        "complete_case_low": delta - sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2),
        "complete_case_high": delta + sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2),
        "full_sample_worst": (k1 - k2 - (40 - n2)) / 40,
        "full_sample_best": (k1 + (40 - n1) - k2) / 40,
    }
    table("itrain_contrast.csv", pd.DataFrame([contrast]), write)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--write", action="store_true")
    a = parser.parse_args()
    extract(a.cache, a.write)

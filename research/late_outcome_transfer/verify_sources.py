"""Verify the registered numeric inputs against the public primary tables."""

import json
import re
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree

import requests

ROOT = Path(__file__).resolve().parent


def passages(pmc):
    url = f"https://www.ncbi.nlm.nih.gov/research/bionlp/RESTful/pmcoa.cgi/BioC_json/{pmc}/unicode"
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response.json()[0]["documents"][0]["passages"]


def table(pmc, table_id):
    record = next(
        p
        for p in passages(pmc)
        if p["infons"].get("id") == table_id and p["infons"].get("type") == "table"
    )
    return [
        [" ".join(" ".join(cell.itertext()).split()) for cell in row]
        for row in ElementTree.fromstring(record["infons"]["xml"]).iter("tr")
    ]


class RegistryText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tokens = []

    def handle_data(self, data):
        if data.strip():
            self.tokens.append(" ".join(data.split()))


def verify(early, followup):
    rows = table("PMC6819655", "Tab2")
    failures = next(row for row in rows if row[0] == "Treatment failure")
    admissions = next(row for row in rows if row[0] == "Hospital readmission")
    for i, arm in enumerate(("azithromycin", "placebo")):
        start = 2 + 3 * i
        n = int(re.search(r"n\s*=\s*(\d+)", rows[0][i + 1])[1])
        if [arm, int(failures[start]), n] not in early["arms"]:
            raise ValueError(f"Day-90 first failures differ for {arm}")
        if (
            list(map(int, admissions[start : start + 2]))
            != followup["recurrent_readmissions_day90_day270"][arm]
        ):
            raise ValueError(f"Recurrent readmissions differ for {arm}")
    response = requests.get(followup["source"], timeout=30)
    response.raise_for_status()
    doc = RegistryText()
    doc.feed(response.text)
    for index, day in enumerate((90, 270)):
        start = doc.tokens.index(f"Treatment failure rate at day {day}")
        pos = doc.tokens.index("Units: Percentage", start)
        group_names = [
            t.lower() for t in doc.tokens[start:pos] if t in ("Azithromycin", "Placebo")
        ]
        if group_names[-2:] != ["azithromycin", "placebo"]:
            raise ValueError("Unexpected registry arm order")
        for i, arm in enumerate(group_names[-2:]):
            if (
                float(doc.tokens[pos + 2 + i].split()[0])
                != followup["arms"][arm][index]
            ):
                raise ValueError(
                    f"Kaplan–Meier estimate differs on day {day} for {arm}"
                )


if __name__ == "__main__":
    verify(
        json.loads((ROOT / "early.json").read_text()),
        json.loads((ROOT / "followup.json").read_text()),
    )
    print("Trial inputs match the public sources")

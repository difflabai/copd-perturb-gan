"""Read the two trial reports, supplement and registered follow-up design."""

import argparse
import csv
import json
import re
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

from forecast import ROOT, save_or_check
from lxml import etree

PMC = "https://pmc-oa-opendata.s3.amazonaws.com/PMC12700255.1/"
EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/"
REG = "https://clinicaltrials.gov/api/v2/studies/"
URLS = {
    "pilot.xml": EPMC + "PMC6909835/fullTextXML",
    "airflow3.xml": EPMC + "PMC12700255/fullTextXML",
    "airflow3.pdf": PMC + "PMC12700255.1.pdf",
    "fig2.jpg": PMC + "rccm.202502-0404OCf2.jpg",
    "fig3.jpg": PMC + "rccm.202502-0404OCf3.jpg",
    "supplement.bin": PMC + "rccm.202502-0404OCS1.docx",
    "airflow3.json": REG + "NCT03639051",
    "airflow4.json": REG + "NCT07051707",
}


def text(node):
    return " ".join("".join(node.itertext()).split())


def count(cell):
    return list(map(int, re.search(r"(\d+)/(\d+)", cell).groups()))


def records(xml, table):
    return [
        [text(cell) for cell in tr]
        for tr in xml.xpath(f'//table-wrap[@id="{table}"]//tr')
    ]


def counts_for_row(rows, label):
    (row,) = [r for r in rows if r[0] == label]
    return {"denervation": count(row[2]), "sham": count(row[4])}


def extract(cache):
    pilot = etree.parse(cache / "pilot.xml")
    (paragraph,) = [
        text(p) for p in pilot.xpath("//body//p") if "Of 31 patients" in text(p)
    ]
    # The text gives no-history TLD then sham, and prior-history sham then TLD.
    no_history = re.findall(r"\((\d+) of (31)\)", paragraph)
    with_history = re.findall(r"(\d+) \(\d+%\) of the (10) were readmitted", paragraph)
    tld_history = re.search(
        r"only (\d+) \(\d+%\) of the (10) were readmitted", paragraph
    ).groups()
    assert len(no_history) == len(with_history) == 2 and with_history[-1] == tld_history
    cells = [no_history[1], with_history[0], no_history[0], tld_history]
    with (ROOT / "development.csv").open() as stream:
        assert cells == [(r["admitted"], r["total"]) for r in csv.DictReader(stream)]
    trial = etree.parse(cache / "airflow3.xml")
    body = text(trial.find("body"))
    prior = (
        float(
            re.search(r"(\d+)% of AIRFLOW-3 patients had one or more prior-year", body)[
                1
            ]
        )
        / 100
    )
    rows = records(trial, "tbl4")
    pos = next(i for i, row in enumerate(rows) if row[0].endswith("1-point increase"))
    tdi = {arm: count(rows[pos + i][3]) for i, arm in [(1, "denervation"), (2, "sham")]}
    safety = {}
    for window, table in [("year", "tbl5"), ("early", "tbl6")]:
        rows = records(trial, table)
        safety[window] = {
            label: counts_for_row(rows, label)
            for label in [
                "All events",
                "COPD exacerbation",
                "Gastrointestinal disorders",
                "All-cause mortality",
            ]
        }
    with ZipFile(cache / "supplement.bin") as archive:
        doc = etree.fromstring(archive.read("word/document.xml"))
    ns = {"w": doc.nsmap["w"]}
    tables = doc.xpath("//w:body/w:tbl", namespaces=ns)

    def word_rows(table):
        return [
            [
                " ".join(c.xpath(".//w:t/text()", namespaces=ns))
                for c in tr.xpath("./w:tc", namespaces=ns)
            ]
            for tr in table.xpath("./w:tr", namespaces=ns)
        ]

    late = counts_for_row(word_rows(tables[11]), "All Events")
    assert "0.988–1.628" in body and "1.62 (95% CI, 0.98–2.69)" in body
    assert "1.12 (95% CI, 0.59–2.11)" in body and "0.793; 95% CI, 0.534–1.177" in body
    registries = {}
    for name in ["airflow3", "airflow4"]:
        registry = json.loads((cache / (name + ".json")).read_text())
        p = registry["protocolSection"]
        registries[name] = {
            "nct": p["identificationModule"]["nctId"],
            "status": p["statusModule"]["overallStatus"],
            "as_updated": p["statusModule"]["lastUpdatePostDateStruct"]["date"],
            "results_posted": registry["hasResults"],
            "masking": p["designModule"]["designInfo"]["maskingInfo"]["masking"],
            "enrollment": p["designModule"]["enrollmentInfo"],
            "primary": p["outcomesModule"]["primaryOutcomes"],
            "secondary": p["outcomesModule"].get("secondaryOutcomes", []),
        }
    rows = records(pilot, "tbl5")
    idx = next(i for i, r in enumerate(rows) if r[0] == "FEV1, ml")
    pilot_fev = {}
    for m in (1, 2):
        row = rows[idx + m]
        pilot_fev[row[0]] = {
            arm: float(row[i].split()[0])
            for i, arm in [(1, "sham"), (2, "denervation")]
        }
    rows = records(trial, "tbl2")
    idx = next(i for i, r in enumerate(rows) if r[0] == "FEV1, L")
    pivotal_fev = {
        arm: float(rows[idx + i][3].split()[0].replace("−", "-"))
        for i, arm in [(1, "denervation"), (2, "sham")]
    }
    return {
        "pilot_fev1_ml": pilot_fev,
        "pivotal_fev1_l": pivotal_fev,
        "prior_fraction": prior,
        "tdi": tdi,
        "safety": safety,
        "later_sae": late,
        "registries": registries,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument(
        "--download",
        action="store_true",
        help="Fetch original documents into the cache",
    )
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.download:
        args.cache.mkdir(parents=True, exist_ok=True)
        for name, url in URLS.items():
            with urlopen(url, timeout=90) as response:
                (args.cache / name).write_bytes(response.read())
    save_or_check(ROOT / "trial_data.json", extract(args.cache), args.write)

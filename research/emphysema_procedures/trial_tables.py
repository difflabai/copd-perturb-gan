"""Check the randomized denominators, external responder rates and competing source estimates."""

import argparse
import subprocess
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree as ET

from sources import save

STORE = "https://pmc-oa-opendata.s3.amazonaws.com/"
ARTICLES = {
    "celeb": "PMC10133584.1/PMC10133584.1.xml",
    "liberate": "PMC7328183.1/PMC7328183.1.xml",
    "supp": "PMC10133584.1/ERJ-02063-2022.Supplement.pdf",
}


def read(folder):
    assets = {}
    for key, ref in ARTICLES.items():
        local = {
            "celeb": "PMC10133584.1.xml",
            "liberate": "liberate.xml",
            "supp": "ERJ-02063-2022.Supplement.pdf",
        }[key]
        assets[key] = (
            (folder / local).read_bytes()
            if folder
            else urlopen(STORE + ref, timeout=40).read()
        )
    doc = ET.fromstring(assets["celeb"])
    words = lambda element: " ".join("".join(element.itertext()).split())
    body = words(doc.find("body"))
    checks = [
        "LVRS (n=41) or BLVR (n=47)",
        "80 participants received treatment (34 LVRS/46 BLVR)",
        "One trial participant randomised to the LVRS group died before surgery",
        "one in the LVRS arm at 5",
        "Seven (15.0%) BLVR recipients",
        "four (8.7%) crossed over",
        "two (4.9%) required a further bronchoscopy",
        "one (2.4%) crossed over",
        "LVRS group and 3 (2) days in the BLVR group",
    ]
    if not all(c in body for c in checks):
        raise ValueError([c for c in checks if c not in body])

    def table(id):
        rows = doc.find(f".//table-wrap[@id='{id}']").findall(".//tbody/tr")
        return {words(r[0]): [words(c) for c in r[1:]] for r in rows}

    tb = table("TB2")
    safety = table("TB3")
    pdf = subprocess.run(
        ["pdftotext", "-layout", "-", "-"],
        input=assets["supp"],
        capture_output=True,
        check=True,
    ).stdout.decode()
    needed = [
        "25: -7 (-11, -1)",
        "34: -1 (-3, 3)",
        "6 (2 to 9)",
        "3.56 (0.18 to 6.93)",
        "Three further participants",
    ]
    clean = " ".join(pdf.split())
    if not all(x in clean for x in needed):
        raise ValueError("Supplement tables or follow-up changed")
    lib = words(ET.fromstring(assets["liberate"]).find("body"))
    for snippet in [
        "41.8% vs. 19.6%",
        "56.2% versus 30.2%",
        "25 m increase",
        "4-point",
    ]:
        if snippet not in lib:
            raise ValueError("LIBERATE report changed: " + snippet)
    return {
        "arms": ["surgery", "valves"],
        "randomized": [41, 47],
        "treated": [34, 46],
        "died_before_procedure": [1, 0],
        "died_after_procedure": [1, 1],
        "repeat_procedure_main_text": [2, 7],
        "crossovers": [1, 4],
        "celeb_change": {
            k: tb[k]
            for k in [
                "i-BODE score",
                "MRC dyspnoea score",
                "ISWT distance (m)",
                "CAT score",
                "c-PPAC Total",
                "Steps per day",
            ]
        },
        "safety": {
            k: safety[k]
            for k in [
                "Mortality",
                "Pneumothorax",
                "Subcutaneous emphysema",
                "Post-surgical air leak",
                "Valve removal",
            ]
        },
        "liberate_valve_response": {"health4": 0.562, "walk25": 0.418},
        "liberate_usual_response": {"health4": 0.302, "walk25": 0.196},
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--folder", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    save("trial_tables.json", read(a.folder), a.write)

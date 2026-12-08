"""Check published clinical estimates against the ICON report and supplement."""

import argparse
import hashlib
import json
import re
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.request import urlopen

import pandas as pd

from data import save

LINKS = {
    "paper.xml": "https://www.ebi.ac.uk/europepmc/webservices/rest/PMC11645284/fullTextXML",
    "supp.pdf": "https://static-content.springer.com/esm/art%3A10.1038%2Fs43587-024-00758-1/MediaObjects/43587_2024_758_MOESM1_ESM.pdf",
    "registry.json": "https://clinicaltrials.gov/api/v2/studies/NCT04990869",
}


def fetch(cache, name):
    p = cache / name
    if not p.exists():
        cache.mkdir(parents=True, exist_ok=True)
        with urlopen(LINKS[name], timeout=60) as r:
            content = r.read()
        p.write_bytes(content)
    return p


def clinical(cache, write):
    pdf = fetch(cache, "supp.pdf")
    assert (
        hashlib.sha256(pdf.read_bytes()).hexdigest()
        == "c30d137b3327c9878c4f124b25057bb91db0d1fd8701db70d83fb27b2d3fe68d"
    )
    supplement = subprocess.check_output(
        ["pdftotext", "-layout", str(pdf), "-"], text=True
    )
    report = ET.parse(fetch(cache, "paper.xml"))
    text = " ".join(" ".join(report.getroot().itertext()).split()).replace("−", "-")
    assert "No serious AEs were observed" in text and "aligned to mm9" in text
    registry = json.loads(fetch(cache, "registry.json").read_bytes())
    assert (
        registry["protocolSection"]["outcomesModule"]["primaryOutcomes"][0]["measure"]
        == "Interleukin-8"
    )
    rows = []
    # The abstract reports the changes in percent; the supplementary table uses log units.
    abstract = " ".join("".join(report.find(".//abstract").itertext()).split()).replace(
        "−", "-"
    )
    comparison = abstract.split("between NR and placebo in IL-8", 1)[1]
    percentages = [
        float(x) for x in re.findall(r"(-?\d+(?:\.\d+)?)%", comparison) if x != "95"
    ]
    assert len(percentages) == 6
    for week, triple in [(6, percentages[:3]), (18, percentages[3:])]:
        rows.append(
            {
                "endpoint": "sputum_IL8",
                "scale": "percent",
                "source": "main report",
                "week": week,
                "difference": triple[0],
                "lower95": triple[1],
                "upper95": triple[2],
            }
        )
    pat = re.compile(r"(-?\d+\.\d+)\s*\(\s*(-?\d+\.\d+)\s+to\s+(-?\d+\.\d+)\s*\)")
    for table, marker, metric, unit in [
        (1, "IL-8, ng/mL", "sputum_IL8", "natural log"),
        (2, "NAD+, µM", "blood_NAD", "µM"),
        (6, "FEV1, % of predicted", "FEV1", "percent predicted"),
        (7, "CAT, score", "CAT", "points"),
        (7, "SGRQ-C, score", "SGRQ-C", "points"),
    ]:
        body = supplement.split(f"Table S{table}.", 1)[1].split(marker, 1)[1]
        for week, word in [(6, "Post,"), (18, "Follow-up,")]:
            section = body.split(word, 1)[1]
            hit = pat.search(section)
            assert hit and hit.start() < 380
            d, lo, hi = map(float, hit.groups())
            rows.append(
                {
                    "endpoint": metric,
                    "scale": unit,
                    "source": f"Table S{table}",
                    "week": week,
                    "difference": d,
                    "lower95": lo,
                    "upper95": hi,
                }
            )
    save(pd.DataFrame(rows), "published", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    clinical(a.cache, a.write)

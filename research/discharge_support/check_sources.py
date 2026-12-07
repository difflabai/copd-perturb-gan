"""Check the investigators' Golnik PDF table and the Garland JATS inpatient rows."""

import argparse
import json
import re
import subprocess
from pathlib import Path
from xml.etree import ElementTree

from data import ROOT


def golnik(pdf):
    page = subprocess.check_output(
        ["pdftotext", "-f", "19", "-l", "19", "-layout", str(pdf), "-"], text=True
    )
    source = json.loads((ROOT / "sources/golnik.json").read_text())
    if "118 to the intervention and 135 to the control" not in page or source[
        "arm_sizes"
    ] != [135, 118]:
        raise ValueError("Golnik arm sizes differ")
    values = []
    for label in (
        "COPD hospitalisation",
        "All-cause hospitalisation",
        "All-cause death",
    ):
        match = re.search(
            rf"^{label}\s+(\d+) \(\d+%\)\s+(\d+) \(\d+%\)", page, re.MULTILINE
        )
        if not match:
            raise ValueError(f"Missing {label} row")
        program, control = map(int, match.groups())
        values.extend([control, program])
    if values != [*source["people_readmitted"], *source["deaths"]]:
        raise ValueError("Golnik counts differ")


def garland(xml):
    table = ElementTree.parse(xml).find(".//table-wrap[@id='t2-copd-13-1325']")
    rows = [
        ["".join(c.itertext()).strip() for c in row] for row in table.findall(".//tr")
    ]
    source = json.loads((ROOT / "sources/garland.json").read_text())
    if rows[0][1:] != ["All-cause readmissions", "COPD-related readmissions"]:
        raise ValueError("Garland endpoint order changed")
    arms = [int(re.search(r"n=(\d+)", cell)[1]) for cell in rows[1][:2]]
    if (
        arms != source["arm_sizes"]
        or rows[2][0] != "Inpatient, n (%)"
        or rows[7][0] != "ED, n (%)"
    ):
        raise ValueError("Unexpected Garland table structure")
    counts = []
    for idx, size in zip((4, 5, 1, 2), arms * 2, strict=True):
        freq = [int(row[idx].split()[0]) for row in rows[3:7]]
        if sum(freq) != size:
            raise ValueError("Readmission categories do not exhaust the arm")
        counts.append(sum(freq[1:]))
    if counts != source["people_readmitted"]:
        raise ValueError("Garland inpatient counts differ")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("golnik_pdf", type=Path)
    parser.add_argument("garland_xml", type=Path)
    args = parser.parse_args()
    golnik(args.golnik_pdf)
    garland(args.garland_xml)
    print("Verified Golnik and Garland arm counts against the investigators’ tables")

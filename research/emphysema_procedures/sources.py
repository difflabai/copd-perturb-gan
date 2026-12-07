"""Recover paired valve outcomes from BeLieVeR-HIFi Table 7 and read the IMPACT counts."""

import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
PDF = "https://njl-admin.nihr.ac.uk/document/download/2003114"
PDF_SHA = "336342e0d96fbe9e68d018a55e8826ba249bcb4ccab4660ea1d831f55694e3da"


def recover(blob):
    if hashlib.sha256(blob).hexdigest() != PDF_SHA:
        raise ValueError("Trial report changed")
    text = subprocess.run(
        ["pdftotext", "-layout", "-", "-"], input=blob, capture_output=True, check=True
    ).stdout.decode()
    table = text.split(
        "TABLE 7 Individual responses to valve placement at 90 days arranged"
    )[-1].split("6MWD, 6-minute walk distance")[0]
    rows = re.findall(
        r"^\s*(\d+)\s*([bc]?)\s+(LUL|RUL|LLL)\s+(No|Yes|NA)\s+([0-3–])\s+([\d.–]+)\s+([\d.–]+)\s+([\d.–]+)\s+([\d.–]+)\s+([\d.–]+)",
        table,
        re.MULTILINE,
    )
    if len(rows) != 25 or len({r[0] for r in rows}) != 25:
        raise ValueError("Expected 25 distinct valve recipients")
    stream = io.StringIO()
    w = csv.writer(stream, lineterminator="\n")
    w.writerow(
        [
            "study_row",
            "footnote",
            "target_lobe",
            "collateral_ventilation",
            "collapse_grade",
            "fev1_relative_percent",
            "rv_l",
            "walk_m",
            "sgrqc_points",
            "endurance_s",
        ]
    )
    for row in rows:
        w.writerow([v.replace("–", "-") if v != "–" else "" for v in row])
    return stream.getvalue()


def save(name, obj, write):
    output = (
        obj
        if isinstance(obj, str)
        else json.dumps(obj, indent=2, allow_nan=False) + "\n"
    )
    path = ROOT / name
    if write:
        path.parent.mkdir(exist_ok=True)
        path.write_text(output)
    elif path.read_text() != output:
        raise ValueError(f"Replay differs at {name}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pdf", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    save(
        "valve_patients.csv",
        recover(a.pdf.read_bytes() if a.pdf else urlopen(PDF, timeout=40).read()),
        a.write,
    )

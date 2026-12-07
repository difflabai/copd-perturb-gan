"""Check published trial measurements against their archived source editions."""

import argparse
import hashlib
import json
import re
import subprocess
import tempfile
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent
BASE = "https://pmc-oa-opendata.s3.amazonaws.com/"
FILES = {
    "PMC6171193.1.xml": (
        "PMC6171193.1/",
        "0ef788cb592f5b4ef4e5475350156c12a2ae35f8b90ecffad02ffb993c0fb495",
    ),
    "12890_2018_720_MOESM3_ESM.doc": (
        "PMC6171193.1/",
        "2d23c2db1a38deeeb5e3a2b3066a5017b46ebd47d5c612dec20d72f4ce2b18cb",
    ),
    "PMC2957540.2.xml": (
        "PMC2957540.2/",
        "0cf7f5775c972e42528b71e580dc11aebfb4b98da7bf10a938d6cef54d16f84e",
    ),
}


def load(name):
    return json.loads((ROOT / name).read_text())


def record(name, value, write):
    if write:
        (ROOT / name).write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")
    elif load(name) != value:
        raise ValueError(f"Result differs from {name}")


def fetch(name, source_dir):
    prefix, expected = FILES[name]
    if source_dir:
        data = (source_dir / name).read_bytes()
    else:
        with urlopen(BASE + prefix + name, timeout=30) as response:
            data = response.read()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Source edition differs for {name}")
    return data


def table(xml, label):
    return [
        ["".join(e.itertext()).strip().replace("·", ".").replace("−", "-") for e in tr]
        for tr in xml.findall(f".//table-wrap[@id='{label}']/table/tbody/tr")
    ]


def sources(src):
    ward = ET.fromstring(fetch("PMC6171193.1.xml", src))
    changes = {}
    for row in table(ward, "Tab2"):
        time, _, _, delta, _ = row[-5:]
        if delta:
            delta = re.sub(r"(?<=-)\s+", "", delta)
            changes[time] = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", delta)]
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "supplement.doc"
        path.write_bytes(fetch("12890_2018_720_MOESM3_ESM.doc", src))
        text = subprocess.check_output(["antiword", "-w", "160", str(path)], text=True)
    counts = {}
    for line in text.split("Table S2:")[0].splitlines():
        fields = [s.strip() for s in line.strip().strip("|").split("|")]
        if len(fields) < 3 or not re.match(r"\d+/\d+ ", fields[1]):
            continue
        counts[fields[0]] = {
            arm: [int(v) for v in k.split()[0].split("/")]
            for arm, k in zip(["air", "oxygen"], fields[1:3], strict=True)
        }
    if len(counts) != 10 or len(changes) != 18:
        raise ValueError(f"Unexpected table sizes {len(counts)}, {len(changes)}")
    ambulance = ET.fromstring(fetch("PMC2957540.2.xml", src))
    rows = table(ambulance, "tbl3")
    deaths = {}
    for group in ["All patients", "Confirmed COPD"]:
        r = next(row for row in rows if row[0] == group)
        deaths[group] = {
            "high_flow": [int(v) for v in r[1].split()[0].split("/")],
            "titrated": [int(v) for v in r[2].split()[0].split("/")],
            "reported_cluster_rr_ci": [float(v) for v in re.findall(r"\d+\.\d+", r[3])],
        }
    ward_text = " ".join("".join(ward.itertext()).split())
    if (
        "Thirteen (31.7%) participants receiving oxygen" not in ward_text
        or "three (7.7%) receiving air" not in ward_text
        or "80 paired" not in ward_text
    ):
        raise ValueError("Paired capillary measurements differ")
    capillary = next(row for row in table(ward, "Tab3") if row[0] == "35")
    cap_n = [int(re.search(r"N\s*=\s*(\d+)", cell)[1]) for cell in capillary[1:3]]
    return {
        "threshold_counts": counts,
        "paired_capillary_35min": {"oxygen": [13, cap_n[0]], "air": [3, cap_n[1]]},
        "adjusted_co2_difference_mmhg_and_95ci": changes,
        "ambulance_mortality": deaths,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    record("observations.json", sources(args.dir), args.write)

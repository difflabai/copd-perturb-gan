"""Check original file hashes, published attendance counts and clinical tables."""

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree as ET

from data import ROOT, read_source


def compact(el):
    return " ".join("".join(el.itertext()).split())


def expect(pattern, text, counts):
    m = re.search(pattern, text)
    if not m or [int(v) for v in m.groups()] != list(counts):
        raise ValueError(f"Published counts disagree with extraction for {pattern}")


def verify(directory):
    manifest = json.loads((ROOT / "sources/files.json").read_text())
    payloads = {}
    for name, source in manifest.items():
        if directory:
            raw = (directory / name).read_bytes()
        else:
            with urlopen(source["url"], timeout=40) as response:
                raw = response.read()
        if "article_text_sha256" in source:
            # Zurich regenerates the wrapper. Verify the full publisher article after its cover.
            txt = subprocess.run(
                ["pdftotext", "-layout", "-", "-"],
                input=raw,
                capture_output=True,
                check=True,
            ).stdout.decode()
            body = " ".join(" ".join(txt.split("\f")[1:]).split()).encode()
            checksum = hashlib.sha256(body).hexdigest()
            expected = source["article_text_sha256"]
        else:
            checksum = hashlib.sha256(raw).hexdigest()
            expected = source["sha256"]
        if checksum != expected:
            raise ValueError(f"Changed source file {name}")
        payloads[name] = raw
    gentofte, _ = read_source("gentofte")
    leicester, _ = read_source("leicester")
    clinical = json.loads((ROOT / "sources/clinical.json").read_text())
    dk = ET.fromstring(payloads["gentofte.xml"])
    uk = ET.fromstring(payloads["leicester.xml"])
    paragraphs = " ".join(compact(p) for p in dk.findall(".//body//p"))
    expect(
        r"with (\d+) in the early pulmonary rehabilitation group and (\d+) in the stable",
        paragraphs,
        gentofte["assigned"],
    )
    expect(
        r"resulted in (\d+) and (\d+) participants", paragraphs, gentofte["analysed"]
    )
    expect(
        r"group, (\d+) \(83%\).*?and (\d+) \(56%\) met",
        paragraphs,
        [gentofte["started"][0], gentofte["completed"][0]],
    )
    expect(
        r"group, (\d+) \(53%\).*?and (\d+) \(34%\) participants were adherent",
        paragraphs,
        [gentofte["started"][1], gentofte["completed"][1]],
    )
    expect(
        r"pulmonary rehabilitation group, (\d+) \(59%\) participants had 128 readmissions versus (\d+)",
        paragraphs,
        clinical["gentofte"]["one_year_people_with_readmission"],
    )
    if (
        "Nine participants died in the early pulmonary rehabilitation group (13%), and six (10%)"
        not in paragraphs
        or clinical["gentofte"]["one_year_deaths"] != [9, 6]
    ):
        raise ValueError("Mortality count mismatch")
    dkrows = dk.findall(".//table-wrap[@id='TB2']//tbody/tr")
    contrasts = [
        compact(row.findall("td")[-2])
        for row in dkrows
        if len(row.findall("td")) == 5
        and compact(row.findall("td")[0]) in ("2 months", "6 months")
    ]
    for i, k in [
        (0, "walk_change_difference_m_at_2mo_ci95"),
        (1, "walk_change_difference_m_at_6mo_ci95"),
        (4, "cat_change_difference_at_2mo_ci95"),
        (5, "cat_change_difference_at_6mo_ci95"),
    ]:
        nums = [
            float(v)
            for v in re.findall(r"-?\d+(?:\.\d+)?", contrasts[i].replace("−", "-"))
        ]
        if nums != clinical["gentofte"][k]:
            raise ValueError(f"Table 2 differs for {k}")
    uk_paragraphs = " ".join(compact(p) for p in uk.findall(".//body//p"))
    expect(
        r"n = (\d+) in the early PR group and n = (\d+) in the D-PEPR group",
        uk_paragraphs,
        leicester["assigned"],
    )
    header = " ".join(
        compact(cell) for cell in uk.findall(".//table-wrap")[1].findall(".//thead//th")
    )
    expect(
        r"Early PR \(n = (\d+)\).*Post D-PEPR \(n = (\d+)\)",
        header,
        leicester["completed"],
    )
    if leicester["completed"] != clinical["leicester"]["paired_walk_after_programme"]:
        raise ValueError("Leicester completer counts differ from outcome table")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--source-dir", type=Path, help="Read the listed originals from a local cache"
    )
    verify(ap.parse_args().source_dir)
    print("Verified six primary files and the linked numerical extractions")

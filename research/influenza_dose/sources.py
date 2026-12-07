"""Extract randomized first-event counts from the source PDFs and Finnish registry."""

import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent
SOURCES = {
    "pooled.pdf": (
        "https://www.vaccinexpert-officine.fr/xperteam/medias/269_31290_media.pdf",
        "6e87f0748e09cf6e40d6f5b3255c2174014e554a95417f878674eab284939601",
    ),
    "listsupp.pdf": (
        "https://ars.els-cdn.com/content/image/1-s2.0-S0140673625017428-mmc1.pdf",
        "af7602da412e4c10169deb66b0afa093e41544bca938ee21db08111154611996",
    ),
    "finland.json": ("https://clinicaltrials.gov/api/v2/studies/NCT04137887", None),
}
ENDPOINTS = [
    "composite",
    "cardiorespiratory",
    "lab_influenza",
    "all_admissions",
    "death",
    "coded_influenza",
    "pneumonia",
]
COLUMNS = [
    "population",
    "outcome",
    "high_events",
    "high_n",
    "standard_events",
    "standard_n",
    "printed_high_events",
]


def pages(path, first, last):
    return subprocess.check_output(
        ["pdftotext", "-f", str(first), "-l", str(last), "-layout", str(path), "-"],
        text=True,
    )


def endpoint_table(page, labels):
    # Tables S8 and S9 use identical endpoint order. Each block ends in Overall.
    counts = re.compile(r"([\d,]+)/([\d,]+)\s+\(([\d.]+)\)")
    rows = []
    for line in page.splitlines():
        pairs = counts.findall(line)
        if not pairs:
            continue
        index, pos = divmod(len(rows), len(labels))
        label = labels[pos]
        assert len(pairs) == 2 and line.strip().startswith(label)
        (high, n_high, percent), (standard, n_standard, _) = pairs
        numbers = [
            int(x.replace(",", "")) for x in (high, n_high, standard, n_standard)
        ]
        printed = numbers[0]
        endpoint = ENDPOINTS[index]
        if (label, endpoint) == ("2022/2023", "coded_influenza"):
            # The high-dose entry is inconsistent with its own percentage and rVE.
            # Use the unique integer consistent with both. Cross-check S8 below.
            assert printed == 42 and "77.8 (" in line
            matches = [
                i
                for i in range(numbers[1] + 1)
                if f"{100 * i / numbers[1]:.2f}" == percent
                and round(100 * (1 - i * numbers[3] / (numbers[1] * numbers[2])), 1)
                == 77.8
            ]
            assert len(matches) == 1
            numbers[0] = matches[0]
        rows.append((label, endpoint, *numbers, printed))
    assert len(rows) == len(ENDPOINTS) * len(labels)
    for endpoint in ENDPOINTS:
        block = [row for row in rows if row[1] == endpoint]
        for i in range(2, 6):
            assert sum(row[i] for row in block[:-1]) == block[-1][i]
    return rows


def ordered(values):
    by_id = {item["groupId"]: int(item["value"]) for item in values}
    return by_id["OG000"], by_id["OG001"]


def extract(cache):
    for name, (url, digest) in SOURCES.items():
        file = cache / name
        if not file.exists():
            response = requests.get(url, timeout=45)
            response.raise_for_status()
            file.write_bytes(response.content)
        if digest and hashlib.sha256(file.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Different source edition at {file}")

    appendix = cache / "listsupp.pdf"
    countries = endpoint_table(
        pages(appendix, 27, 28), ["DANFLU-2", "GALFLU", "Overall"]
    )
    seasons = endpoint_table(
        pages(appendix, 29, 30), ["2022/2023", "2023/2024", "2024/2025", "Overall"]
    )
    assert [r for r in countries if r[0] == "Overall"] == [
        r for r in seasons if r[0] == "Overall"
    ]
    rows = countries + [r for r in seasons if r[0] != "Overall"]
    source = pages(cache / "pooled.pdf", 7, 7)
    section = source.split("Chronic lung disease", 1)[1].split("Immunosuppression", 1)[
        0
    ]
    for label, line in zip(
        ["no_CLD", "CLD"], section.strip().splitlines()[1:], strict=True
    ):
        numbers = [
            (int(y), int(n.replace(" ", "")))
            for y, n in re.findall(r"(\d+)/([\d ]+) \(", line)
        ]
        assert len(numbers) == 2
        rows.append((label, "composite", *numbers[0], *numbers[1], numbers[0][0]))

    study = json.loads((cache / "finland.json").read_text())
    assert study["protocolSection"]["identificationModule"]["nctId"] == "NCT04137887"
    measures = study["resultsSection"]["outcomeMeasuresModule"]["outcomeMeasures"]
    m = next(
        x
        for x in measures
        if x["title"]
        == "Number of Participants With Primary Discharge Diagnoses for Various Respiratory and Circulatory Diseases"
    )
    assert "influenza and pneumonia (J09-J18)" in m["description"]
    assert [(g["id"], g["title"]) for g in m["groups"]] == [
        ("OG000", "Group 1: QIV-HD"),
        ("OG001", "Group 2: QIV-SD"),
    ]
    nh, ns = ordered(m["denoms"][0]["counts"])
    for title, outcome in [
        ("Influenza and pneumonia", "composite"),
        ("Influenza", "coded_influenza"),
        ("Pneumonia", "pneumonia"),
    ]:
        cls = next(c for c in m["classes"] if c["title"] == title)
        yh, ys = ordered(cls["categories"][0]["measurements"])
        rows.append(("FinFluHD", outcome, yh, nh, ys, ns, yh))
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path, help="Directory for source downloads")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(COLUMNS)
    writer.writerows(extract(args.cache))
    archive = ROOT / "outcomes.csv"
    if args.write:
        archive.write_text(out.getvalue())
    else:
        assert archive.read_text() == out.getvalue()

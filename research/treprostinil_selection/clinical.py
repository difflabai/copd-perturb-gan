"""Check trial registries and primary tables; export outcomes needed for scoring."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent
SOURCES = {
    "perfect": (
        "PMC11154754.1",
        "f503cbff31341435898ffb38bb6b81df8db76c07e676e531b837e81e45b2ed33",
    ),
    "posthoc": (
        "PMC11446833.1",
        "60a0a6a27fd71d402247a07b6de50a1d2260911cb2bffcf8dcf28c8cf3aa2cc9",
    ),
}
REGISTRIES = {"perfect": "NCT03496623", "increase": "NCT02630316"}


def load(url, cache):
    if cache is not None:
        return cache.read_bytes()
    with urlopen(url, timeout=35) as stream:
        return stream.read()


def tables(key, cache):
    accession, digest = SOURCES[key]
    raw = load(
        f"https://pmc-oa-opendata.s3.amazonaws.com/{accession}/{accession}.xml",
        cache / f"{key}.xml" if cache else None,
    )
    assert hashlib.sha256(raw).hexdigest() == digest
    tree = ET.fromstring(raw)
    return {
        t.get("id"): [
            [" ".join("".join(c.itertext()).split()) for c in row]
            for row in t.findall(".//tr")
        ]
        for t in tree.findall(".//table-wrap")
    }


def registry(key, cache):
    record = json.loads(
        load(
            "https://clinicaltrials.gov/api/v2/studies/" + REGISTRIES[key],
            cache / f"{key}-reg.json" if cache else None,
        )
    )
    assert record["protocolSection"]["identificationModule"]["nctId"] == REGISTRIES[key]
    return record["resultsSection"]


def gather(cache):
    paper = tables("perfect", cache)
    post = tables("posthoc", cache)
    r = registry("perfect", cache)
    reg_safety = registry("increase", cache)["adverseEventsModule"]["eventGroups"]
    with (ROOT / "increase.csv").open() as s:
        source = list(csv.DictReader(s))
    assert [group["title"] for group in reg_safety] == [
        "Placebo",
        "Active Inhaled Treprostinil",
    ]
    for a, b in zip(reg_safety[::-1], source, strict=True):
        assert (a["seriousNumAtRisk"], a["seriousNumAffected"]) == (
            int(b["total"]),
            int(b["serious"]),
        )
    sae = {
        g["title"]: [
            g["seriousNumAffected"],
            g["seriousNumAtRisk"],
            g["deathsNumAffected"],
        ]
        for g in r["adverseEventsModule"]["eventGroups"]
    }
    sae_row = next(row for row in paper["TB3"] if row[0] == "Subjects with ≥1 SAEs")
    assert [int(c.split()[0]) for c in sae_row[1:]] == [
        sae[k][0] for k in ["Run-In", "Treprostinil", "Placebo"]
    ]
    outcome = r["outcomeMeasuresModule"]["outcomeMeasures"][0]
    assert "Walk Distance" in outcome["title"]
    reg = outcome["classes"][-1]
    counts = [int(e["value"]) for e in reg["denoms"][0]["counts"]]
    means = [float(e["value"]) for e in reg["categories"][0]["measurements"]]
    t = paper["TB2"]
    walk = {}
    for j, key in enumerate(
        ["crossover_drug", "crossover_placebo", "parallel_drug", "parallel_placebo"], 1
    ):
        n = int(t[3][j]) if t[3][0].startswith("Patients") else None
        meansd = [
            row[j].replace("−", "-").split("±") for row in t if row[0] == "Mean±sd"
        ]
        med = [float(row[j]) for row in t if row[0] == "Median"]
        extrema = [
            [float(c) for c in row[j].replace("−", "-").split("–")]
            for row in t
            if row[0].startswith("Minimum")
        ]
        assert n == counts[j - 1] and means[j - 1] == float(meansd[-1][0])
        walk[key] = {
            "n": n,
            "baseline_mean": float(meansd[0][0]),
            "baseline_median": med[0],
            "baseline_range": extrema[0],
            "change_mean": float(meansd[-1][0]),
            "change_sd": float(meansd[-1][1]),
            "change_median": med[-1],
            "change_range": extrema[-1],
        }
    responders = [[int(row[1]), int(row[4])] for row in post["pul212430-tbl-0001"][1:]]
    deaths = [[int(row[12]), int(row[8]), int(row[11])] for row in paper["TB5"][1:-1]]
    flow = r["participantFlowModule"]["periods"]
    exposed = []
    for period in flow[-2:]:
        m = next(m for m in period["milestones"] if "Least 1 Dose" in m["type"])
        exposed.append([int(a["numSubjects"]) for a in m["achievements"]])
    assert exposed == [[0, 32, 32, 6, 6], [0, 20, 28, 0, 0]]
    return {
        "walk": walk,
        "safety": sae,
        "responders_fev1_mpap": responders,
        "deaths_fev1_mpap_dlco": deaths,
        "both_exposures": sum(exposed[-1]),
        "active_only": sae["Treprostinil"][1] - sum(exposed[-1]),
        "placebo_only": sae["Placebo"][1] - sum(exposed[-1]),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    result = json.dumps(gather(args.cache), sort_keys=True, indent=2) + "\n"
    dest = ROOT / "clinical.json"
    if args.write:
        dest.write_text(result)
    else:
        assert dest.read_text() == result
    print(
        "Verified walking and safety summaries, exposure overlap, seven responders and six deaths."
    )

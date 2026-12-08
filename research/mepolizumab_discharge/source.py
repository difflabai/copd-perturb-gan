"""Extract registered first-event curves for the 100-mg and comparator arms."""

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
NCTS = {
    "metrex": "NCT02105948",
    "metreo": "NCT02105961",
    "matinee": "NCT04133909",
    "help": "NCT04075331",
}
ARM = ("placebo", "mepolizumab")
WEEKS = (8, 16, 24, 32, 40, 48, 52)
HASHES = {
    "matinee": "222ac870f81e40284d88e9fbaad688e51330f39be91f4ecfb75893f6e6c8ff71",
    "metreo": "19ee27c9326f50b94b2084f38896c19edd1f04fd4b51a7a0ba6ba12fc9bfc9f0",
    "metrex": "534bfccf591a5b9bc9c4fb80250afcaca5a5cebeffff5ca1b8afd3199e22da32",
    "help": "28d1c0ea42961f977711e029c518031f2a549d1474d7d0afec247f0970a451f7",
}


def registry(study, cache=None):
    if cache:
        data = (cache / f"{study}.json").read_bytes()
    else:
        with urlopen(
            "https://clinicaltrials.gov/api/v2/studies/" + NCTS[study], timeout=30
        ) as response:
            data = response.read()
    record = json.loads(data)
    assert record["protocolSection"]["identificationModule"]["nctId"] == NCTS[study]
    results = record["resultsSection"]
    canonical = json.dumps(results, sort_keys=True, separators=(",", ":")).encode()
    if hashlib.sha256(canonical).hexdigest() != HASHES[study]:
        raise ValueError(f"{study} posted results have changed")
    return results


def save(name, rows, write):
    f = io.StringIO()
    w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    p = ROOT / name
    if write:
        p.write_text(f.getvalue())
    else:
        assert p.read_text() == f.getvalue(), name


def read(name):
    with (ROOT / name).open() as f:
        return list(csv.DictReader(f))


def curve(study, cache=None):
    m = registry(study, cache)["outcomeMeasuresModule"]["outcomeMeasures"][
        {"metrex": 2, "metreo": 1, "matinee": 1}[study]
    ]
    assert m["title"].startswith("Time to First Moderate")
    arm_map = {
        g["id"]: ("placebo" if "placebo" in g["title"].lower() else "mepolizumab")
        for g in m["groups"]
        if "300 mg" not in g["title"]
    }
    assert sorted(arm_map.values()) == sorted(ARM)
    out = []
    for c in m["classes"]:
        week = int(c["title"].split()[-1])
        if week not in WEEKS:
            continue
        for v in c["categories"][0]["measurements"]:
            if v["groupId"] in arm_map:
                out.append(
                    {
                        "study": study,
                        "week": week,
                        "arm": arm_map[v["groupId"]],
                        "risk": float(v["value"]) / 100,
                        "low": float(v["lowerLimit"]) / 100,
                        "high": float(v["upperLimit"]) / 100,
                    }
                )
    assert len(out) == 2 * len(WEEKS)
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    save(
        "development.csv",
        curve("metrex", args.cache) + curve("metreo", args.cache),
        args.write,
    )

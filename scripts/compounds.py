"""Fetch PubChem structures for the pilot panel or the frozen discovery shortlist."""

import argparse
import csv
from pathlib import Path
from urllib.parse import quote

import requests

PANEL = (
    "iloprost",
    "misoprostol",
    "amlexanox",
    "tretinoin",
    "losartan",
    "roflumilast",
    "metformin",
    "pirfenidone",
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--discovery", action="store_true")
    args = parser.parse_args()
    names = PANEL
    path = Path("data/compounds.csv")
    if args.discovery:
        with Path("results/discovery/discovery_ranks.csv").open() as f:
            names = [r["drug"] for r in csv.DictReader(f) if r["selection"]]
        if len(names) != 6:
            raise ValueError("Expected three hits and three comparators")
        path = Path("data/discovery_compounds.csv")
    rows = []
    for name in names:
        url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{quote(name, safe='')}/property/SMILES/JSON"
        resp = requests.get(url, timeout=45)
        resp.raise_for_status()
        (item,) = resp.json()["PropertyTable"]["Properties"]
        rows.append((name, item["CID"], item["SMILES"], url))
    with path.with_suffix(".part").open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["drug", "pubchem_cid", "smiles", "source"])
        writer.writerows(rows)
    path.with_suffix(".part").replace(path)


if __name__ == "__main__":
    main()

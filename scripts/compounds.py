"""Fetch structures only for the panel fixed in the pilot protocol."""

import csv
from pathlib import Path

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
    rows = []
    for name in PANEL:
        url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{name}/property/SMILES/JSON"
        resp = requests.get(url, timeout=45)
        resp.raise_for_status()
        (item,) = resp.json()["PropertyTable"]["Properties"]
        rows.append((name, item["CID"], item["SMILES"], url))
    path = Path("data/compounds.csv")
    with path.with_suffix(".part").open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["drug", "pubchem_cid", "smiles", "source"])
        writer.writerows(rows)
    path.with_suffix(".part").replace(path)


if __name__ == "__main__":
    main()

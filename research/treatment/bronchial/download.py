"""Fetch six public files for the biopsy check and verify their SHA-256 hashes."""

import argparse
import shutil
from pathlib import Path

import requests

from sources import checked

GEO = "https://ftp.ncbi.nlm.nih.gov/geo/"
HBE = "https://pmc-oa-opendata.s3.amazonaws.com/PMC6357449.1/12920_2018_467_MOESM"
URLS = {
    "GSE83233_series_matrix.txt.gz": GEO
    + "series/GSE83nnn/GSE83233/matrix/GSE83233_series_matrix.txt.gz",
    "GSE83233_family.soft.gz": GEO
    + "series/GSE83nnn/GSE83233/soft/GSE83233_family.soft.gz",
    "GSE36221_series_matrix.txt.gz": GEO
    + "series/GSE36nnn/GSE36221/matrix/GSE36221_series_matrix.txt.gz",
    "GPL6244.annot.gz": GEO + "platforms/GPL6nnn/GPL6244/annot/GPL6244.annot.gz",
    **{f"hbe{i}.xlsx": HBE + str(i) + "_ESM.xlsx" for i in (5, 9)},
}
if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    a = ap.parse_args()
    a.folder.mkdir(parents=True, exist_ok=True)
    for name, url in URLS.items():
        dest = a.folder / name
        if not dest.exists():
            temp = dest.with_suffix(dest.suffix + ".part")
            with (
                requests.get(url, stream=True, timeout=180) as r,
                temp.open("wb") as out,
            ):
                r.raise_for_status()
                shutil.copyfileobj(r.raw, out)
            temp.replace(dest)
        print(checked(a.folder, name).name)

"""Fetch only the public sources used for the culture comparison."""

import argparse
import gzip
import hashlib
import json
import re
import shutil
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent / "matched"
FTP = "https://ftp.ncbi.nlm.nih.gov/geo"
PLATFORM = "GPL15207.table"
MANIFEST = json.loads((ROOT / "sources.json").read_text())
LOCAL = {"GPL570.annot.gz", "hgnc_complete_set.txt"}


def location(name):
    if name == PLATFORM:
        return FTP + "/platforms/GPL15nnn/GPL15207/soft/GPL15207_family.soft.gz"
    if name.startswith("Homo_sapiens"):
        return "https://ftp.ensembl.org/pub/release-83/gtf/homo_sapiens/" + name
    code = name.split("_", 1)[0]
    if not re.fullmatch(r"GS[EM]\d+", code):
        raise ValueError("Unknown source")
    a, b = ("series", "matrix") if code[2] == "E" else ("samples", "suppl")
    return f"{FTP}/{a}/{code[:-3]}nnn/{code}/{b}/{name}"


def path(folder, name):
    if name == PLATFORM:
        return folder / (name + ".gz")
    if name.startswith(("Homo_sapiens", "GSM")):
        return folder / "tx" / name
    return folder / name


def verify(p, name):
    with gzip.open(p, "rb") if name == PLATFORM else p.open("rb") as h:
        digest = hashlib.file_digest(h, "sha256").hexdigest()
    if digest != MANIFEST[name]:
        raise ValueError(f"Changed source {name}")
    return p


def extract(src, dest):
    """Stop after the platform, before unrelated studies in the family download."""
    with gzip.GzipFile(fileobj=src) as h, gzip.open(dest, "wb") as out:
        active = False
        for line in h:
            if line.rstrip() == b"!platform_table_begin":
                active = True
            if active:
                out.write(line)
            if active and line.rstrip() == b"!platform_table_end":
                return
        raise ValueError("Missing annotation")


def fetch(folder):
    for name in sorted(MANIFEST.keys() - LOCAL):
        p = path(folder, name)
        p.parent.mkdir(parents=True, exist_ok=True)
        if not p.exists():
            temp = p.with_suffix(".part")
            with requests.get(location(name), stream=True, timeout=180) as r:
                r.raise_for_status()
                if name == PLATFORM:
                    extract(r.raw, temp)
                else:
                    with temp.open("wb") as h:
                        shutil.copyfileobj(r.raw, h)
            verify(temp, name).replace(p)
        print(verify(p, name).name, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    fetch(p.parse_args().folder)

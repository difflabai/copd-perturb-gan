"""Check for reused vehicle CEL files. Never download any treated CEL file."""

import argparse
import csv
import gzip
import hashlib
import re
import time
from pathlib import Path
from urllib.parse import urlsplit

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from benchmark import export

EXPOSURE = "GSE253052"
EXPOSURE_HASH = "d932e228d18851a3867bd60a5d461f7a78b95de3f3e5c470a9dd8144239bf29f"


def vehicles(folder, name):
    p = folder / (name + "_series_matrix.txt.gz")
    urls = []
    with gzip.open(p, "rt") as handle:
        for raw in handle:
            if raw.startswith("!series_matrix_table_begin"):
                break
            key = raw.split("\t")[0]
            if key not in {"!Sample_title", "!Sample_supplementary_file"}:
                continue
            entries = next(csv.reader([raw], delimiter="\t"))[1:]
            if key == "!Sample_title":
                labels = entries
            elif all(e.lower().endswith(".cel.gz") for e in entries):
                urls.append(entries)
    (files,) = urls
    out = {}
    for title, item in zip(labels, files, strict=True):
        untreated = re.fullmatch(
            r"(C\d+)" if name == EXPOSURE else r"Basal cells - COPD \[(C\d+)\]", title
        )
        if not untreated:
            continue
        path = urlsplit(item)
        assert (
            path.hostname == "ftp.ncbi.nlm.nih.gov"
            and path.path.startswith("/geo/samples/")
            and ".." not in path.path
        )
        label = untreated.group(1)
        assert label not in out
        out[label] = "https://ftp.ncbi.nlm.nih.gov" + path.path
    assert len(out) == 8
    return out


def fetch(session, url, folder):
    name = folder / Path(url).name
    if not name.exists():
        data = session.get(url, timeout=(12, 90))
        data.raise_for_status()
        payload = gzip.decompress(data.content)
        assert len(payload) > 1000000
        name.write_bytes(data.content)
        time.sleep(0.4)
    else:
        payload = gzip.decompress(name.read_bytes())
    return hashlib.sha256(payload).hexdigest(), len(payload)


def main(folder, write):
    donors = [vehicles(folder, n) for n in ("GSE137557", EXPOSURE)]
    assert set(donors[0]) == set(donors[1])
    dest = folder / "basal_vehicle"
    dest.mkdir(exist_ok=True)
    rows = []
    session = requests.Session()
    session.mount(
        "https://",
        HTTPAdapter(
            max_retries=Retry(
                total=3, backoff_factor=1.0, status_forcelist=(429, 500, 502, 503, 504)
            )
        ),
    )
    for i, key in enumerate(sorted(donors[0], key=lambda k: int(k[1:]))):
        (before, nb), (after, na) = [fetch(session, d[key], dest) for d in donors]
        print(i + 1, nb, na, before == after, flush=True)
        rows.append(
            {"order": i + 1, "earlier": before, "later": after, "same": before == after}
        )
    results = pd.DataFrame(rows)
    assert results.earlier.is_unique and results.later.is_unique
    export("vehicle_hashes.csv", results, write)
    print("Shared files", len(set(results.earlier) & set(results.later)))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    main(args.folder, args.write)

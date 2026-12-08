"""Extract osteoglycin measurements and donor phenotypes from the GEO series matrices."""

import argparse
import csv
import gzip
import hashlib
import json
import shutil
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
BASE = "https://ftp.ncbi.nlm.nih.gov/geo"
PLATFORMS = {
    "GPL10558": "GSE76925",
    "GPL14550": "GSE47460",
    "GPL6480": "GSE47460",
    "GPL5175": "GSE27597",
}


def inputs(cache, name):
    item = json.loads((HERE / "sources.json").read_text())[name]
    path = cache / name
    if not path.exists():
        with NamedTemporaryFile(dir=cache, delete=False) as tmp:
            temp = Path(tmp.name)
        try:
            with urlopen(item["url"], timeout=90) as response, temp.open("wb") as out:
                if name.endswith(".platform.tsv"):
                    with gzip.GzipFile(fileobj=response) as source:
                        for line in source:
                            if line.strip() == b"!platform_table_begin":
                                break
                        for line in source:
                            if line.strip() == b"!platform_table_end":
                                break
                            out.write(line)
                else:
                    shutil.copyfileobj(response, out)
            if digest(temp) != item["sha256"]:
                raise ValueError(f"Upstream input changed for {name}")
            temp.replace(path)
        finally:
            temp.unlink(missing_ok=True)
    if digest(path) != item["sha256"]:
        raise ValueError(f"Input digest differs for {name}")
    return path


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def probe_ids(platform, cache):
    csv.field_size_limit(10000000)
    if platform == "GPL10558":
        path = inputs(cache, "GPL10558.annot.gz")
        with gzip.open(path, "rt") as f:
            for line in f:
                if line.strip().lower() == "!platform_table_begin":
                    break
            return {
                r["ID"]
                for r in csv.DictReader(f, delimiter="\t")
                if r["Gene symbol"] == "OGN"
            }
    with inputs(cache, platform + ".platform.tsv").open() as f:
        hits = set()
        for r in csv.DictReader(f, delimiter="\t"):
            if platform == "GPL5175":
                entries = [x.split(" // ") for x in r["gene_assignment"].split(" /// ")]
                symbols = {parts[1] for parts in entries if len(parts) > 1}
                match = symbols == {"OGN"}
            else:
                match = r["GENE_SYMBOL"] == "OGN"
            if match:
                hits.add(r["ID"])
    return hits


def extract(platform, cache):
    series = PLATFORMS[platform]
    name = (
        "bulk.tsv.gz"
        if platform == "GPL10558"
        else f"{series}-{platform}_series_matrix.txt.gz"
    )
    selected = probe_ids(platform, cache)
    with gzip.open(inputs(cache, name), "rt") as f:
        rows = csv.reader(f, delimiter="\t")
        chars = []
        for row in rows:
            if not row:
                continue
            if row[0] == "!Sample_title":
                titles = row[1:]
            elif row[0] == "!Sample_geo_accession":
                accessions = row[1:]
            elif row[0] == "!Sample_characteristics_ch1":
                chars.append(row[1:])
            elif row[0] == "!series_matrix_table_begin":
                break
        assert next(rows)[1:] == accessions
        probes = {r[0]: list(map(float, r[1:])) for r in rows if r and r[0] in selected}
    if not probes:
        raise ValueError(
            f"Unmatched OGN probe IDs on {platform}: {selected - probes.keys()}"
        )
    meta = pd.DataFrame(
        [
            {
                key.lower(): val
                for cell in cells
                if cell
                for key, sep, val in [cell.partition(": ")]
                if sep
            }
            for cells in zip(*chars)
        ],
        index=accessions,
    )
    meta["ogn"] = np.mean(list(probes.values()), axis=0)
    assert np.isfinite(meta.ogn).all()
    meta["title"] = titles
    meta["platform"] = platform
    print(
        platform,
        len(meta),
        "samples, OGN probes",
        sorted(probes),
        "annotated but absent",
        sorted(selected - probes.keys()),
    )
    return meta.rename_axis("gsm").reset_index()


def development(cache):
    df = extract("GPL10558", cache).query("copd == 'case'").copy()
    df = df.rename(columns={"fev1.pp": "fev1", "id": "donor"})
    df["fev1"] = pd.to_numeric(df["fev1"], errors="coerce")
    df = df.dropna(subset=["fev1", "donor"])
    assert df.donor.is_unique
    df["quartile"] = np.digitize(df.ogn, df.ogn.quantile([0.25, 0.5, 0.75]))
    return df[["donor", "gsm", "ogn", "fev1", "quartile", "age", "sex", "packyears"]]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    a.cache.mkdir(parents=True, exist_ok=True)
    save_csv(development(a.cache), "development.csv", a.write)


def save_csv(frame, name, write):
    value = frame.to_csv(index=False, float_format="%.10g", lineterminator="\n")
    path = HERE / name
    if write:
        path.write_text(value)
    elif path.read_text() != value:
        raise ValueError(f"Result differs for {name}")


if __name__ == "__main__":
    main()

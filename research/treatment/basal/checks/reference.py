"""Plate comparability in the earlier GSE137557 reference series."""

import argparse
import csv
import gzip
import hashlib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from urllib.parse import urlsplit

import pandas as pd
import requests
from cohort import BASAL, BASAL_HASH
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from read_cel import acquire, cel, fetch, save


def former(folder):
    p = folder / (BASAL + "_series_matrix.txt.gz")
    assert hashlib.sha256(p.read_bytes()).hexdigest() == BASAL_HASH
    with gzip.open(p, "rt") as f:
        for row in csv.reader(f, delimiter="\t"):
            if not row:
                continue
            if row[0] == "!Sample_title":
                labs = row[1:]
            if row[0] == "!Sample_supplementary_file" and row[1].endswith(".CEL.gz"):
                urls = row[1:]
            if row[0] == "!series_matrix_table_begin":
                break
    assert len(labs) == len(urls) == 28
    s = requests.Session()
    s.mount(
        "https://",
        HTTPAdapter(
            max_retries=Retry(
                total=4, backoff_factor=1, status_forcelist=(429, 500, 502, 503, 504)
            )
        ),
    )
    dest = folder / "basal_vehicle"
    dest.mkdir(exist_ok=True)
    old = []
    for label, ftp in zip(labs, urls, strict=True):
        parts = urlsplit(ftp)
        assert parts.hostname == "ftp.ncbi.nlm.nih.gov"
        assert re.fullmatch(
            r"/geo/samples/GSM4081nnn/GSM40817\d\d/suppl/GSM40817\d\d_[A-Za-z0-9_]+\.CEL\.gz",
            parts.path,
        )
        url = "https://ftp.ncbi.nlm.nih.gov" + parts.path
        sha, n = fetch(s, url, dest)
        data = gzip.decompress((dest / Path(url).name).read_bytes())
        stage, diagnosis = re.fullmatch(
            r"(Basal|Differentiated) cells - (Normal|COPD) \[.*?\]", label
        ).groups()
        old.append(dict(stage=stage, group=diagnosis, sha256=sha, size=n, **cel(data)))
        print("Reference", len(old), flush=True)
    return pd.DataFrame(old)


def locations(ref, treatment):
    assert len(ref) == ref.sha256.nunique() == 28
    df = pd.concat(
        [
            ref,
            treatment.assign(
                stage="Basal",
                group=treatment.treated.map({True: "quercetin", False: "vehicle"}),
            ),
        ],
        ignore_index=True,
    )
    xy = df.well.str.extract(r"^([A-Za-z]+)(\d+)$")
    df["row"] = xy[0].fillna("")
    df["column"] = xy[1].fillna("")
    pairs = (
        [
            (("Basal", "Normal"), ("Basal", "COPD")),
            (("Differentiated", "Normal"), ("Differentiated", "COPD")),
        ]
        + [(("Basal", grp), ("Differentiated", grp)) for grp in ["COPD", "Normal"]]
        + [
            (("Basal", grp), ("Basal", compare))
            for grp in ["Normal", "COPD"]
            for compare in ["vehicle", "quercetin"]
        ]
    )
    out = []
    for k, l in pairs:
        a, b = [df[df.stage.eq(stage) & df.group.eq(group)] for stage, group in [k, l]]
        assert len(a) == len(b) or ("Differentiated" in l and "Basal" in k)
        for metric in [
            "sha256",
            "body",
            "date",
            "plate",
            "well",
            "row",
            "column",
            "instrument",
            "chip",
        ]:
            va, vb = [set(s[metric]) - {""} for s in (a, b)]
            out.append(
                {
                    "first": "_".join(k),
                    "second": "_".join(l),
                    "metric": metric,
                    "n1": len(a),
                    "n2": len(b),
                    "distinct1": len(va),
                    "distinct2": len(vb),
                    "shared": len(va & vb),
                    "unknown": a[metric].eq("").sum() + b[metric].eq("").sum(),
                    "matched1": a[metric].isin(vb).sum(),
                    "matched2": b[metric].isin(va).sum(),
                }
            )
    return pd.DataFrame(out)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    x = former(args.folder)
    table = locations(x, acquire(args.folder))
    save("reference_files.csv", x[["stage", "group", "sha256", "size"]], args.write)
    save("locations.csv", table, args.write)
    print(
        table.loc[table.metric.isin(["plate", "column", "body"])].to_string(index=False)
    )

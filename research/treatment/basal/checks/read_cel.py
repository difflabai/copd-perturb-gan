"""Post-lock technical checks on GSE253052. Export aggregate metadata only."""

import argparse
import csv
import gzip
import hashlib
import io
import re
import struct
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlsplit

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from vehicle import EXPOSURE, EXPOSURE_HASH, fetch


def save(file, x, write):
    p = HERE / file
    txt = x.to_csv(index=False, lineterminator="\n", float_format="%.10g")
    if write:
        p.write_text(txt)
    elif p.read_text() != txt:
        raise ValueError(file + " does not replay")


def sources(folder):
    p = folder / (EXPOSURE + "_series_matrix.txt.gz")
    assert hashlib.sha256(p.read_bytes()).hexdigest() == EXPOSURE_HASH
    lines = (
        gzip.decompress(p.read_bytes())
        .decode()
        .split("!series_matrix_table_begin")[0]
        .splitlines()
    )
    for row in csv.reader(lines, delimiter="\t"):
        if not row:
            continue
        if row[0] == "!Sample_title":
            labels = row[1:]
        if row[0] == "!Sample_supplementary_file" and row[1].endswith(".CEL.gz"):
            urls = row[1:]
    assert len(urls) == len(labels) == 16
    assert [n + "-Q" for n in labels[:8]] == labels[8:]
    for label, url in zip(labels, urls, strict=True):
        parts = urlsplit(url)
        assert parts.hostname == "ftp.ncbi.nlm.nih.gov"
        assert re.fullmatch(
            r"/geo/samples/GSM8012nnn/GSM80129\d\d/suppl/GSM80129\d\d_[A-Za-z0-9_-]+\.CEL\.gz",
            parts.path,
        )
        yield label.endswith("-Q"), "https://ftp.ncbi.nlm.nih.gov" + parts.path


def cel(data):
    buf = io.BytesIO(data)
    magic, version, n, offset = struct.unpack(">BBII", buf.read(10))
    if (magic, version) != (59, 1) or not 1 <= n < 10 or not 0 < offset < len(data):
        raise ValueError("Invalid CEL")

    def count():
        k = struct.unpack(">I", buf.read(4))[0]
        if k > offset:
            raise ValueError("Invalid field length")
        return k

    def blob():
        return buf.read(count())

    def wide():
        return buf.read(count() * 2).decode("utf-16-be")

    fields = defaultdict(set)

    def header(depth):
        assert depth <= 6
        blob()
        blob()
        wide()
        wide()
        for _ in range(count()):
            key = wide()
            value = blob()
            mime = wide()
            if mime in ("text/plain", "text/ascii"):
                fields[key].add(
                    value.decode(
                        "utf-16-be" if mime == "text/plain" else "ascii"
                    ).rstrip("\0")
                )
        for _ in range(count()):
            header(depth + 1)

    header(0)
    assert buf.tell() <= offset

    def get(key):
        vs = fields["affymetrix-" + key]
        vs.discard("")
        if len(vs) > 1:
            raise ValueError("Ambiguous " + key)
        return next(iter(vs), "")

    stamp = get("scan-date")
    out = {
        "scan": stamp,
        "date": stamp[:10],
        "plate": get("ArrayPlateGUID"),
        "barcode": get("plate-barcode"),
        "well": get("plate-peg-wellposition"),
        "instrument": get("scanner-id"),
        "chip": get("array-type"),
        "body": hashlib.sha256(data[offset:]).hexdigest(),
    }
    return out


def acquire(folder):
    s = requests.Session()
    s.mount(
        "https://",
        HTTPAdapter(
            max_retries=Retry(
                total=3, backoff_factor=1.0, status_forcelist=(429, 500, 502, 503, 504)
            )
        ),
    )
    rows = []
    for treatment, url in sources(folder):
        dest = folder / ("basal_treated" if treatment else "basal_vehicle")
        dest.mkdir(exist_ok=True)
        sha, n = fetch(s, url, dest)
        print("Reading array", len(rows) + 1, "of 16", flush=True)
        data = gzip.decompress((dest / Path(url).name).read_bytes())
        rows.append({"treated": treatment, "sha256": sha, "size": n, **cel(data)})
    return pd.DataFrame(rows)


def report(t):
    assert t.treated.sum() == 8 and t.sha256.nunique() == 16
    checks = []
    for f in (
        "sha256",
        "body",
        "date",
        "scan",
        "plate",
        "barcode",
        "well",
        "instrument",
        "chip",
    ):
        a, b = [set(t.loc[t.treated.eq(k), f]) - {""} for k in (False, True)]
        checks.append(
            {
                "feature": f,
                "vehicle_distinct": len(a),
                "treated_distinct": len(b),
                "shared": len(a & b),
                "unknown": int(t[f].eq("").sum()),
                "total_distinct": len(a | b),
            }
        )
    rows = []
    for field in ["scan", "well"]:
        if t[field].eq("").any():
            continue
        if field == "well":
            a = t.well.str.extract(r"^([A-Za-z]+)(\d+)$")
            if a.isna().any().any():
                continue
            axes = {"row": a[0], "column": a[1].astype(int)}
        else:
            axes = {"order": t.scan}
        for key, v in axes.items():
            r = v.rank(method="average")
            dif = r[t.treated].to_numpy()[:, None] - r[~t.treated].to_numpy()[None, :]
            rows.append(
                {
                    "feature": field + "_" + key,
                    "vehicle_mean_rank": r[~t.treated].mean(),
                    "treated_mean_rank": r[t.treated].mean(),
                    "later_fraction": ((dif > 0) + 0.5 * (dif == 0)).mean(),
                    "vehicle_levels": v[~t.treated].nunique(),
                    "treated_levels": v[t.treated].nunique(),
                    "shared_levels": len(set(v[t.treated]) & set(v[~t.treated])),
                    "pair_matches": (
                        v[t.treated].to_numpy() == v[~t.treated].to_numpy()
                    ).sum(),
                }
            )
    return pd.DataFrame(checks), pd.DataFrame(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    study = acquire(args.folder)
    meta, axis = report(study)
    assert len(axis) > 0
    save("acquisition.csv", meta, args.write)
    save("order.csv", axis, args.write)
    save("raw_files.csv", study[["treated", "sha256", "size"]], args.write)
    print(meta.to_string(index=False))
    print(axis.to_string(index=False))

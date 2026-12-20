"""Read only the first 64 KiB of each compressed public GEO array file."""

import argparse
import csv
import gzip
import hashlib
import re
import subprocess
import zlib
from pathlib import Path

import pandas as pd

SOURCE = (56341, 37147)
TOTAL = {56341: 22, 37147: 269}
HERE = Path(__file__).resolve().parent

SIZE = 65536


def files(g, n):
    out = {}
    with gzip.open(g / f"GSE{n}_series_matrix.txt.gz", "rt") as f:
        for r in csv.reader(f, delimiter="\t"):
            if not r:
                continue
            if r[0] == "!series_matrix_table_begin":
                break
            if r[0] in ["!Sample_geo_accession", "!Sample_supplementary_file"]:
                if r[0] in out:
                    raise ValueError("Repeated files per sample")
                out[r[0]] = r[1:]
    u = {}
    for name, url in zip(
        out["!Sample_geo_accession"], out["!Sample_supplementary_file"], strict=True
    ):
        if not re.fullmatch(r"GSM[0-9]+", name):
            raise ValueError("Invalid accession")
        prefix = (
            f"https://ftp.ncbi.nlm.nih.gov/geo/samples/{name[:-3]}nnn/{name}/suppl/"
        )
        url = url.replace("ftp://", "https://", 1)
        if (
            not url.startswith(prefix + name + "_")
            or not url.lower().endswith(".cel.gz")
            or ".." in url
            or name in u
        ):
            raise ValueError("Invalid file")
        u[name] = url
    if len(u) != TOTAL[n]:
        raise ValueError("Missing CEL")
    return u


def fetch(url, file):
    if not file.exists():
        data = subprocess.run(
            [
                "curl",
                "--fail",
                "--silent",
                "--show-error",
                "--retry",
                "3",
                "--max-time",
                "45",
                "--max-filesize",
                str(SIZE),
                "--range",
                f"0-{SIZE - 1}",
                url,
            ],
            check=True,
            stdout=subprocess.PIPE,
        ).stdout
        if len(data) != SIZE:
            raise ValueError("Partial download")
        with file.open("xb") as w:
            w.write(data)
    return file.read_bytes()


def parse(data, n):
    if len(data) != SIZE:
        raise ValueError("Changed range")
    raw = zlib.decompressobj(31).decompress(data, 2**20)
    if raw.startswith((b"[CEL]", b"@\0\0\0")):
        if b"DatHeader=" not in raw[:8192]:
            raise ValueError("Wrong CEL header")
        line = raw.split(b"DatHeader=", 1)[1].split(b"\n", 1)[0][:1000]
        dates = re.findall(rb"\d\d/\d\d/\d\d \d\d:\d\d:\d\d", line)
        fmt = "%m/%d/%y %H:%M:%S"
        scanner = None
    else:
        if not raw.startswith(b";\1"):
            raise ValueError("Wrong Calvin format")
        header = raw[:16384].replace(b"\0", b"")
        dates = re.findall(
            rb"affymetrix-scan-date.{0,6}?(20\d\d-\d\d-\d\dT\d\d:\d\d:\d\dZ)", header
        )
        fmt = "%Y-%m-%dT%H:%M:%SZ"
        ids = re.findall(
            rb"affymetrix-scanner-serialnumber.{0,4}?([0-9]{4,12})", header
        )
        scanner = hashlib.sha256(ids[0]).hexdigest() if len(ids) == 1 else None
    if len(dates) != 1:
        raise ValueError("Uncertain timestamp")
    return pd.to_datetime(dates[0].decode(), format=fmt), scanner


def dates(g, folder, n, download=False):
    where = folder.resolve() / "headers"
    if where.is_relative_to(HERE.parents[2]):
        raise ValueError("Keep participant information outside the repository")
    where.parent.mkdir(mode=0o700, exist_ok=True, parents=True)
    where.mkdir(exist_ok=True, mode=0o700)
    mapping = files(g, n)
    ref = hashlib.sha256()
    rows = []
    for i, (name, url) in enumerate(mapping.items()):
        path = where / (name + ".bin")
        data = fetch(url, path) if download else path.read_bytes()
        ref.update(data)
        stamp, scanner = parse(data, n)
        rows.append({"scan": stamp, "scanner": scanner})
        if download and (i + 1) % 20 == 0:
            print(n, "loaded", i + 1, flush=True)
    frame = pd.DataFrame(rows, index=mapping.keys())
    if not frame.index.is_unique:
        raise ValueError("Repeated accession")
    return frame, ref.hexdigest()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("raw", type=Path)
    p.add_argument("folder", type=Path)
    a = p.parse_args()
    for n in SOURCE:
        frames, digest = dates(a.raw, a.folder, n, True)
        print(n, len(frames), digest[:16])

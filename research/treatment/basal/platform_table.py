"""Read only the GPL block, well before the sample blocks in the GEO archive."""

import argparse
import gzip
import hashlib
import shutil
import tempfile
from pathlib import Path

import requests

URL = "https://ftp.ncbi.nlm.nih.gov/geo/platforms/GPL17nnn/GPL17692/soft/GPL17692_family.soft.gz"
SHA = "6444536e950c457c46eea5707ffb6d30bb3531c01d28e908383b531903a8968b"


def prefix(stream, dest):
    with gzip.GzipFile(fileobj=stream) as data, tempfile.TemporaryFile() as output:
        h = hashlib.sha256()
        started = False
        for line in data:
            if line.startswith(b"^PLATFORM = GPL17692"):
                started = True
            if line.startswith(b"^SAMPLE"):
                raise ValueError("No end of annotation table")
            output.write(line)
            h.update(line)
            if line.rstrip() == b"!platform_table_end":
                break
        if not started or h.hexdigest() != SHA:
            raise ValueError("GEO prefix differs from the study snapshot")
        output.seek(0)
        if dest.exists():
            with dest.open("rb") as existing:
                if hashlib.file_digest(existing, "sha256").hexdigest() != SHA:
                    raise ValueError("Existing annotation differs")
        else:
            with dest.open("xb") as f:
                shutil.copyfileobj(output, f)
        print("GPL17692", SHA)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--archive", type=Path)
    args = p.parse_args()
    dest = args.folder / "GPL17692.txt"
    if args.archive:
        with args.archive.open("rb") as f:
            prefix(f, dest)
    elif dest.exists():
        with dest.open("rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == SHA
    else:
        with requests.get(URL, stream=True, timeout=(16, 90)) as response:
            response.raise_for_status()
            prefix(response.raw, dest)

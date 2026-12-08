"""Download and verify public sources without changing the archived observations."""

import hashlib
from pathlib import Path
from urllib.request import Request, urlopen

FILES = {
    "silswal_figures": (
        "figures.zip",
        "https://ndownloader.figshare.com/files/51400712",
        "dfd3e2aa713a43eaccd29f1c5ead9c53f0c8b43524984b23ce88a829167e746b",
    ),
    "silswal_tables": (
        "tables.zip",
        "https://ndownloader.figshare.com/files/51400718",
        "5c53d3fdffa61ed26bdb41d6de097ec76bac76b3a57a602532fd3e58ee23f4d7",
    ),
    "silswal": (
        "neso.xml",
        "https://pmc-oa-opendata.s3.amazonaws.com/PMC12188546.1/PMC12188546.1.xml",
        "73bfd8cb6f4656d4fd409375b2dc8baccc4cca02b690a31c7743c0d3bc1ac637",
    ),
    "sloane": (
        "sloane.xml",
        "https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0039809&type=manuscript",
        "723a337df3119da94ae596d462de48cb7bf2e0f84821ae7c550a36d170a2bb42",
    ),
    "sloane_fig": (
        "sloane_fig5.tif",
        "https://journals.plos.org/plosone/article/figure/image?size=original&id=10.1371/journal.pone.0039809.g005",
        "579babb6850b6e10b39ae7a5b95bba8a5683f43f2d1c7a0a1360ca2c72a0ee36",
    ),
    "trial": (
        "NCT03085485.json",
        "https://clinicaltrials.gov/api/v2/studies/NCT03085485",
        "df4c3595cde951df7644e7a4de7a57ca6d4dcc73e49fd0ea39c127f622f7ba07",
    ),
}


def document(cache: Path, key: str):
    name, url, sha = FILES[key]
    path = cache / name
    if path.exists():
        data = path.read_bytes()
    else:
        req = Request(url, headers={"User-Agent": "DiffLab-Research/1.0"})
        with urlopen(req, timeout=50) as response:
            data = response.read()
    if hashlib.sha256(data).hexdigest() != sha:
        raise ValueError(f"Source changed: {name}")
    if not path.exists():
        cache.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return path

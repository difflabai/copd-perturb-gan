"""Fetch the published participant file and assign outcome-blind study folds."""

import hashlib
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.error import URLError
from urllib.request import Request, urlopen

import numpy as np

from cohort import FILENAME, MIRROR_URL, SHA256, URL, read_participants


def download_source():
    for url in (URL, MIRROR_URL):
        request = Request(url, headers={"User-Agent": "difflab-research-reproduction"})
        try:
            with urlopen(request, timeout=60) as response:
                content = response.read()
        except (URLError, TimeoutError) as error:
            failure = error
            continue
        if hashlib.sha256(content).hexdigest() == SHA256:
            return content
        failure = ValueError(f"unexpected content from {url}")
    raise ValueError(
        "Neither publisher URL returned the checksummed participant file"
    ) from failure


def participants():
    cache = Path(
        os.environ.get(
            "PARTICIPANT_SOURCE_CACHE",
            Path.home() / ".cache" / "difflab-participant-outcomes",
        )
    )
    cache.mkdir(parents=True, exist_ok=True)
    path = cache / FILENAME
    if not path.exists():
        content = download_source()
        with NamedTemporaryFile(dir=cache, delete=False) as temp:
            temp.write(content)
        os.replace(temp.name, path)
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("source checksum mismatch")
    df = read_participants(path)
    if df.index.isna().any() or not df.index.is_unique:
        raise ValueError("requires one row per participant")
    hashes = [
        hashlib.sha256(f"participant-v17-20261205/{i}".encode()).hexdigest()
        for i in df.index
    ]
    df = df.assign(key=hashes).sort_values("key").reset_index(drop=True)
    df["fold"] = np.arange(len(df)) % 5
    return df

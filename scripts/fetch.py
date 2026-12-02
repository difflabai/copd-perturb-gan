"""Acquire and verify the exact public inputs named in data/sources.json."""

import argparse
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import NamedTemporaryFile

import requests


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def fetch(item, verify_only):
    path = Path("data/raw") / item["file"]
    if path.exists():
        if path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise ValueError(f"{path} differs from the pinned input")
        return path
    if verify_only:
        raise FileNotFoundError(path)
    with NamedTemporaryFile(dir=path.parent, delete=False) as f:
        temp = Path(f.name)
    try:
        with (
            requests.get(item["url"], stream=True, timeout=(15, 90)) as resp,
            temp.open("wb") as f,
        ):
            resp.raise_for_status()
            for block in resp.iter_content(1024 * 1024):
                f.write(block)
        if temp.stat().st_size != item["bytes"] or digest(temp) != item["sha256"]:
            raise ValueError(
                f"Upstream bytes changed for {path}. See data/sources.json."
            )
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    Path("data/raw").mkdir(parents=True, exist_ok=True)
    sources = json.loads(Path("data/sources.json").read_text())
    with ThreadPoolExecutor(max_workers=3) as pool:
        for path in pool.map(lambda entry: fetch(entry, args.verify_only), sources):
            print(path, flush=True)


if __name__ == "__main__":
    main()

"""Use the separate 19Q4 screen to flag responses that could reflect cell loss."""

import argparse
import hashlib
import urllib.request

import numpy as np
import pandas as pd

from enrol import CACHE, PROJECTS, place
from responses import partition
from viability import FILES, local

A549 = "ACH-000681"
AGGREGATE = "09"
MD5 = "47ee90bbca457ed07c238f1803018033"
ORIGIN = "https://ndownloader.figshare.com/files/202377"


def verify_content(key, content):
    if key == AGGREGATE:
        # Check against the deposit manifest in article 9393293 v4.
        valid = (
            len(content) == 41254209
            and hashlib.md5(content, usedforsecurity=False).hexdigest() == MD5
        )
    else:
        valid = hashlib.sha256(content).hexdigest() == FILES[key]
    if not valid:
        raise ValueError("Digest failed on " + key)


def download(held):
    if held:
        partition(True)
    CACHE.mkdir(parents=True, exist_ok=True)
    for k in [*FILES, AGGREGATE] if held else FILES:
        path = CACHE / ("prism" + k)
        if not path.exists():
            with urllib.request.urlopen(ORIGIN + k, timeout=180) as f:
                data = f.read()
            verify_content(k, data)
            path.write_bytes(data)
        verify_content(k, path.read_bytes())
        print(k, path.name, path.stat().st_size, flush=True)


def cell_ids(lines):
    # The row manifest also identifies the ten assay controls absent from the collapsed matrix.
    controls = {f"CONTROL_BARCODE_{i}" for i in range(1, 11)}
    if not lines.index.is_unique or not controls.issubset(lines.index):
        raise ValueError("Wrong barcode manifest")
    if not lines.loc[sorted(controls), ["depmap_id", "ccle_name"]].eq("NA").all().all():
        raise ValueError("Cell marked as a control barcode")
    actual = set(lines.index) - controls
    if len(actual) != 578 or A549 not in actual:
        raise ValueError("Unexpected cell-line panel")
    return actual


def matrix():
    partition(True)
    lines = pd.read_csv(local("18"), keep_default_na=False).set_index(
        "row_name", verify_integrity=True
    )
    drugs = pd.read_csv(local("15"), keep_default_na=False).set_index(
        "column_name", verify_integrity=True
    )
    if lines.loc[A549, "ccle_name"] != "A549_LUNG":
        raise ValueError("Check lung line")
    path = CACHE / ("prism" + AGGREGATE)
    verify_content(AGGREGATE, path.read_bytes())
    x = pd.read_csv(path, index_col=0, float_precision="round_trip")
    if not (
        x.index.is_unique
        and x.columns.is_unique
        and set(x.index) == cell_ids(lines)
        and set(x.columns) == set(drugs.index)
    ):
        raise ValueError("Mismatch to PRISM identities")
    if np.isinf(x.to_numpy()).any():
        raise ValueError("Check matrix")
    return x


def summarize(x, mapping, keys, lung):
    if not x.index.is_unique or A549 not in x.index or not x.columns.is_unique:
        raise ValueError("Repeated lines, columns or missing A549")
    if (
        not mapping.column_name.is_unique
        or not mapping.dose.between(2, 3).all()
        or not set(mapping.column_name).issubset(x.columns)
        or not set(mapping.key).issubset(keys)
    ):
        raise ValueError("Unclear mapping")
    v = x.loc[:, mapping.column_name].T.copy()
    v.index = mapping.key
    per_line = v.groupby(level=0).median().reindex(keys)
    n = per_line.notna().sum(axis=1)
    median = per_line.median(axis=1, skipna=True)
    lung_value = per_line[A549]
    broad = median.le(-1) & n.ge(100)
    single = lung_value.le(-1)
    alert = broad | (lung & single)
    coverage = n.ge(100) & (lung_value.notna() if lung else True)
    q = pd.DataFrame(
        {
            "measurements": mapping.groupby("key").size().reindex(keys, fill_value=0),
            "lines": n,
            "median_log2": median,
            "A549_log2": lung_value,
            "cross_line": np.where(
                n.lt(100), "unknown", np.where(broad, "warning", "clear")
            ),
            "A549": np.where(
                lung_value.isna(), "unknown", np.where(single, "warning", "clear")
            ),
            "growth": np.where(
                alert, "warning", np.where(coverage, "clear", "unknown")
            ),
        }
    )
    return q.rename_axis("key")


def profiles(d, keys, x):
    if d not in PROJECTS:
        raise ValueError("Unknown tissue")
    links = pd.read_csv(place(d) / "viability_links.csv", keep_default_na=False)
    return summarize(x, links.loc[links.test], keys, d == "copd")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--held", action="store_true")
    args = parser.parse_args()
    download(args.held)
    if args.held:
        print(matrix().shape)

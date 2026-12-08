"""Build paired signed LINCS responses without using reserved genes for fitting."""

import hashlib
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DRUGS = ("am580", "isotretinoin", "retinoic acid", "tretinoin")
LUNG = {"A549", "HCC515"}
RESERVED = LUNG | {"MCF7"}
PATTERN = re.compile(r"^(\S+) (\S+) (\d+)H-(.+)-([\d.]+)$")


def records(raw, heldout):
    sources = {
        r["file"]: r
        for r in json.loads((HERE.parents[1] / "data/sources.json").read_text())
    }
    lists = {}
    meta = {}
    for direction in ("up", "down"):
        name = f"L1000_{direction}.gmt"
        with (raw / name).open("rb") as stream:
            assert (
                hashlib.file_digest(stream, "sha256").hexdigest()
                == sources[name]["sha256"]
            )
        sets = {}
        with (raw / name).open() as stream:
            for line in stream:
                key, rest = line.rstrip("\n").split("\t", 1)
                m = PATTERN.fullmatch(key)
                if not m or m[4] not in DRUGS or (m[2] in RESERVED) != heldout:
                    continue
                assert key not in sets
                _description, *genes = rest.split("\t")
                sets[key] = {gene.strip().upper() for gene in genes if gene.strip()}
                meta[key] = (m[4], m[2], int(m[3]), float(m[5]))
        lists[direction] = sets
    assert lists["up"].keys() == lists["down"].keys()
    for key in sorted(meta):
        up, down = (lists[d][key] for d in ("up", "down"))
        signed = {g: int(g in up) - int(g in down) for g in sorted(up | down)}
        yield key, *meta[key], pd.Series(signed, dtype=float)


def training(raw):
    rows = list(records(raw, False))
    observations = (
        pd.DataFrame({key: sig for key, *_, sig in rows}).fillna(0).sort_index().T
    )
    index = pd.MultiIndex.from_tuples(
        [(r[1], r[2]) for r in rows], names=["drug", "line"]
    )
    observations.index = index
    return observations.groupby(level=["drug", "line"]).mean().sort_index()


def project(units):
    matrix = units.to_numpy()
    center = matrix.mean(axis=0)
    _, _, axes = np.linalg.svd(matrix - center, full_matrices=False)
    axes = axes[:4].copy()
    for axis in axes:
        if axis[np.argmax(abs(axis))] < 0:
            axis *= -1
    scores = (matrix - center) @ axes.T
    sd = scores.std(axis=0)
    assert (sd > 0).all()
    return center, axes, sd, scores / sd

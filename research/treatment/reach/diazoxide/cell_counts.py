"""Recover channel transcripts per person and same-cell observations without pooling donors."""

import argparse
import gzip
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CILIA = HERE.parents[1] / "cilia"
sys.path[:0] = [str(CILIA), str(ROOT / "scripts")]

# isort: off
from atlas_cells import HASHES, smoke
import independent

GENES = ("ABCC9", "KCNJ11", "KCNJ8", "ABCC8", "FOXJ1", "DNAI1", "RGS5")
NAMES = ("Basal", "Ciliated", "Pericyte", "Smooth-Muscle")
PAIRS = [(g, k) for g in ("ABCC9", "ABCC8") for k in ("KCNJ11", "KCNJ8")]


def save(path, data, write):
    if path.suffix == ".json":
        b = (json.dumps(data, indent=2, allow_nan=False) + "\n").encode()
    else:
        b = data.to_csv(index=False, lineterminator="\n", float_format="%.17g").encode()
    if write:
        path.write_bytes(b)
    elif path.read_bytes() != b:
        raise ValueError("Replay failed " + str(path))


def verify(folder, manifest):
    for f, check in manifest.items():
        with (folder / f).open("rb") as handle:
            if hashlib.file_digest(handle, "sha256").hexdigest() != check:
                raise ValueError("Source hash " + f)


def aggregate(meta, depth, x):
    if (
        not (len(meta) == len(depth) == len(x))
        or len(set(meta.index)) != len(meta)
        or (depth <= 0).any()
        or (x < 0).any().any()
        or (x.sum(axis=1) > depth).any()
    ):
        raise ValueError("Cell or count mismatch")
    v = meta.reset_index(drop=True).copy()
    v["depth"] = np.asarray(depth)
    v["cells"] = 1
    for g in GENES:
        a = x[g].to_numpy()
        v[g] = a
        v[g + "_cells"] = (a > 0).astype(int)
    for g, k in PAIRS:
        v[g + "_" + k] = ((v[g] > 0) & (v[k] > 0)).astype(int)
    return v.groupby(
        ["donor", "group", "smoke", "type"], as_index=False, dropna=False
    ).sum(numeric_only=True)


def atlas(raw):
    verify(raw, HASHES)
    m = pd.read_csv(raw / "metadata.tsv.gz", sep="\t").set_index(
        "CellBarcode_Identity", verify_integrity=True
    )
    bars = pd.read_csv(raw / "AllCells.cellBarcodes.txt.gz", header=None)[0]
    if not bars.is_unique or not bars.isin(m.index).all():
        raise ValueError("Barcodes")
    m = m.loc[bars].rename(
        columns={
            "Subject_Identity": "donor",
            "Disease_Identity": "group",
            "Subclass_Cell_Identity": "type",
        }
    )
    m["smoke"] = m.donor.map(smoke(raw)).fillna("unknown")
    selected = (m.type.isin(NAMES) & m.group.isin(["COPD", "Control"])).to_numpy()
    names = pd.read_csv(
        raw / "AllCells.GeneIDs.txt.gz", sep="\t"
    ).HGNC_EnsemblAlt_GeneID
    if not (names.value_counts().reindex(GENES) == 1).all():
        raise ValueError("Missing or ambiguous gene")
    codes = pd.Categorical(names, categories=GENES).codes
    counts = np.zeros((len(m), len(GENES)), dtype=np.int64)
    totals = np.zeros(len(m), dtype=np.int64)
    with gzip.open(raw / "RawCounts_Sparse.mtx.gz", "rb") as f:
        if not f.readline().startswith(b"%%MatrixMarket"):
            raise ValueError("Raw counts")
        ng, nc, nrows = map(int, f.readline().split())
        if len(names) != ng or len(m) != nc:
            raise ValueError("Matrix dimensions")
        n = 0
        while b := f.read(8388608):
            b = b + f.readline()
            i, j, z = np.fromstring(b, dtype=np.int32, sep=" ").reshape(-1, 3).T
            if min(i.min(), j.min(), z.min()) < 1 or i.max() > ng or j.max() > nc:
                raise ValueError("Invalid entry")
            col = j - 1
            totals += np.bincount(col, weights=z, minlength=len(m)).astype(np.int64)
            ix = codes[i - 1]
            use = ix >= 0
            np.add.at(counts, (col[use], ix[use]), z[use])
            if (n + len(i)) // 100000000 != n // 100000000:
                print(n + len(i), flush=True)
            n += len(i)
        if n != nrows:
            raise ValueError("Raw records")
    t = m.iloc[np.flatnonzero(selected)]
    summary = aggregate(
        t[["donor", "group", "smoke", "type"]],
        totals[selected],
        pd.DataFrame(counts[selected], columns=GENES),
    )
    previous = pd.read_csv(CILIA / "atlas_subjects.csv")
    for kind in ("Basal", "Ciliated"):
        found = summary.loc[summary.type.eq(kind)].set_index(
            "donor", verify_integrity=True
        )
        np.testing.assert_array_equal(
            found.cells.reindex(previous.donor, fill_value=0), previous[kind]
        )
    print("Atlas", ng, nc, nrows, len(t), flush=True)
    return summary, {
        "genes": ng,
        "cells": nc,
        "rows": nrows,
        "analyzed": len(t),
        "aligned_depth": int((totals == m.nUMI.to_numpy()).sum()),
    }


def small(raw):
    entries = json.loads((ROOT / "data/sources.json").read_text())
    manifest = {
        r["file"]: r["sha256"]
        for r in entries
        if r["file"].startswith("GSE171541")
        or r["file"] == "rhapsody_cell_label.py.txt"
    }
    if len(manifest) != 4:
        raise ValueError("Genome sources")
    verify(raw, manifest)
    independent.RAW = raw
    labels = pd.read_csv(
        raw / "GSE171541_CellType_Metadata.txt.gz", sep="\t"
    ).set_index("cell_id", verify_integrity=True)
    meta = independent.cohort()
    with gzip.open(raw / "GSE171541_UMI_count.txt.gz", "rb") as f:
        gene, *columns = f.readline().decode().rstrip().split("\t")
        bar = independent.decode(columns, independent.label_maps())
        if (
            gene != "gene"
            or len(bar) != len(labels)
            or not bar.dropna().is_unique
            or len(bar.dropna()) < 0.98 * len(labels)
            or not bar.dropna().isin(labels.index).all()
        ):
            raise ValueError("Matrix headers")
        types = labels.reindex(bar).cell_type.map(
            {"ciliated cells": "Ciliated", "stromal cells": "Stromal"}
        )
        idx = np.flatnonzero(types.notna())
        t = pd.DataFrame(
            {
                "type": types.iloc[idx].to_numpy(),
                "donor": [columns[i].split("_")[0] for i in idx],
            }
        )
        d = meta.loc[t.donor]
        t["group"] = np.where(
            d.disease.eq("COPD"),
            "COPD",
            np.where(d.age.ge(40), "Older control", "Younger control"),
        )
        t["smoke"] = d.group.to_numpy()
        depth = np.zeros(len(t), dtype=np.int64)
        counts = {}
        n = 0
        for line in f:
            name, values = line.split(b"\t", 1)
            s = name.decode()
            a = np.fromstring(values, dtype=np.int32, sep="\t")
            if len(a) != len(columns) or a.min() < 0:
                raise ValueError("Row " + s)
            depth += a[idx]
            if s in GENES:
                if s in counts:
                    raise ValueError("Repeated name " + s)
                counts[s] = a[idx]
            n += 1
    if set(counts) != set(GENES):
        raise ValueError("Missing genes " + str(set(GENES) - set(counts)))
    print("Second cohort", n, len(columns), len(t), flush=True)
    return aggregate(t, depth, pd.DataFrame(counts)), {
        "genes": n,
        "cells": len(bar),
        "mapped": len(bar.dropna()),
        "analyzed": len(t),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=["atlas", "small"])
    p.add_argument("raw", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    result, source = (atlas if a.mode == "atlas" else small)(a.raw)
    save(HERE / (a.mode + ".csv"), result, a.write)
    save(HERE / (a.mode + ".json"), source, a.write)

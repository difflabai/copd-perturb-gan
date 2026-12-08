"""Build deterministic donor profiles for prompting and a disjoint untreated contrast."""

import argparse
import gzip
import hashlib
import json
import sys
from pathlib import Path

import h5py
import numpy as np
import pandas as pd
from scipy import sparse

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from atlas import column
from primary import geo_header


def reference_genes(snapshot, genes):
    mean_file = snapshot / "decoders/tahoe/mean_delta_global.json"
    digest = hashlib.sha256(mean_file.read_bytes()).hexdigest()
    if digest != "a1aede845f37e3273573fcbc54173c479289d1486172c8796ca3c7063fba8407":
        raise ValueError("Reference differs from the pinned CellGemma decoder")
    common = sorted(set(json.loads(mean_file.read_text())).intersection(genes))
    return gzip.compress(("\n".join(common) + "\n").encode(), mtime=0)


def build(raw, snapshot):
    names = ["exposed-at2.h5ad", "GSE173896_series_matrix.txt.gz"]
    sources = {
        row["file"]: row for row in json.loads((ROOT / "data/sources.json").read_text())
    }
    for name in names:
        with (raw / name).open("rb") as stream:
            assert (
                hashlib.file_digest(stream, "sha256").hexdigest()
                == sources[name]["sha256"]
            )
    rows = geo_header(raw / names[1])
    donors = next(r[1:] for r in rows if r[0] == "!Sample_title")
    characteristics = [r[1:] for r in rows if r[0] == "!Sample_characteristics_ch1"]
    groups = {}
    for donor, tags in zip(donors, zip(*characteristics), strict=True):
        terms = " ".join(tags).lower()
        labels = [
            label
            for term, label in [
                ("non-copd smokers", "smoking control"),
                ("never smokers", "never smoker"),
                ("copd patients", "COPD"),
            ]
            if term in terms
        ]
        assert len(labels) == 1
        groups[donor] = labels[0]
    with h5py.File(raw / names[0]) as f:
        donors = column(f, "obs/donor_id")
        cap = column(f, "obs/author_cell_type") == "Capillary_Cell"
        genes = column(f, "raw/var/feature_name")
        x = f["raw/X"]
        counts = sparse.csr_matrix(
            (x["data"][:], x["indices"][:], x["indptr"][:]), shape=x.attrs["shape"]
        )[cap]
    assert set(donors) == set(groups) and np.all(counts.data >= 0)
    subjects = donors[cap]
    totals = {
        d: np.asarray(counts[subjects == d].sum(axis=0)).ravel() for d in sorted(groups)
    }
    matrix = pd.DataFrame(totals, index=genes).groupby(level=0, sort=True).sum()
    matrix = np.log1p(10000 * matrix / matrix.sum())
    info = pd.DataFrame(
        [(d, g, int((subjects == d).sum())) for d, g in groups.items()],
        columns=["donor", "group", "capillary_cells"],
    ).sort_values(["capillary_cells", "donor"], ascending=[False, True])
    info["role"] = "excluded"
    reserve = (info.group.isin(["COPD", "smoking control"])) & (
        info.capillary_cells >= 100
    )
    info.loc[reserve, "role"] = "reserved"
    info.loc[info[info.group == "COPD"].index[:3], "role"] = "prompt"
    info.to_csv(HERE / "donors.csv", index=False)
    (HERE / "reference_genes.txt.gz").write_bytes(
        reference_genes(snapshot, matrix.index)
    )
    # Keep full precision for exact repeatable ranking, including nearly tied gene counts.
    matrix.to_csv(
        HERE / "capillary.csv.gz",
        compression={"method": "gzip", "mtime": 0},
        index_label="gene",
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("raw", type=Path)
    p.add_argument("--snapshot", type=Path, required=True)
    args = p.parse_args()
    build(args.raw, args.snapshot)

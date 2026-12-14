"""Donor-matched airway expression. Keep drug-containing samples closed until choices are fixed."""

import argparse
import csv
import gzip
import hashlib
import re
import sys
import tarfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
CORE = HERE.parent / "mechanisms"
ROUND = HERE.parents[1] / "rounds" / "2026-12-12-inflamed-airway"
sys.path.insert(0, str(CORE))
from enrol import save

META = "GSE116927_series_matrix.txt.gz"
DATA = "GSE116927_RAW.tar"
GTF = "Homo_sapiens.GRCh38.91.gtf.gz"
FILES = {
    META: "fa4394dbc035602f7a640c3b86b7ec36b37ca6bf5b6b4ca2c3b977fca7a03325",
    DATA: "9c315cd21bc42be0afec22e834fb77c8737fda17d28ffeb49ecf63bf63a7d15b",
    GTF: "1abe442ea2ba90c022545be71c4e7b95b66d45c8c9e4e4ec3788b6be440b598d",
}
TITLES = {
    1: ("Vehicle", "Geldanamycin", "ISOX"),
    2: ("Vehicle", "IL13", "IL13+Geldanamycin"),
}
CONTROLS = {(2, "Vehicle"), (2, "IL13")}
DONORS = list(range(1, 9))


def check(root):
    for name, digest in FILES.items():
        with (root / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError("Invalid input " + name)


def labels(root):
    meta = {}
    with gzip.open(root / META, "rt") as f:
        for row in csv.reader(f, delimiter="\t"):
            if row and row[0] in (
                "!Sample_title",
                "!Sample_geo_accession",
                "!Sample_supplementary_file_1",
            ):
                if row[0] in meta:
                    raise ValueError("Duplicate metadata")
                meta[row[0]] = row[1:]
    out = []
    for label, key, name in zip(
        *(
            meta[k]
            for k in [
                "!Sample_title",
                "!Sample_geo_accession",
                "!Sample_supplementary_file_1",
            ]
        ),
        strict=True,
    ):
        m = re.fullmatch(r"Batch([12])_([^_]+)_Biological_Replicate_([1-8])", label)
        if m is None:
            raise ValueError("Unknown title")
        batch, arm, donor = int(m[1]), m[2], int(m[3])
        j = TITLES[batch].index(arm)
        i = (donor - 1) * 3 + j
        filename = Path(name).name
        if (
            key != f"GSM{3264346 + (batch - 1) * 24 + i}"
            or filename != f"{key}_XAM{batch * 2 - 1}_{i + 1:02}.tsv.gz"
        ):
            raise ValueError("Unverified sample")
        out.append(
            {"batch": batch, "donor": donor, "arm": arm, "id": key, "file": filename}
        )
    t = pd.DataFrame(out)
    if (
        len(t) != 48
        or not t.id.is_unique
        or t.duplicated(["batch", "donor", "arm"]).any()
    ):
        raise ValueError("Unmatched replicates")
    return t


def mapping(root):
    lookup = {}
    conflicts = set()
    with gzip.open(root / GTF, "rt") as f:
        for row in f:
            if row.startswith("#"):
                continue
            fields = row.rstrip().split("\t")
            if fields[2] != "transcript":
                continue
            attr = dict(re.findall(r'(\w+) "([^"]+)"', fields[8]))
            s = attr.get("gene_name")
            if not s:
                continue
            key = attr["transcript_id"].split(".")[0]
            if lookup.setdefault(key, s) != s:
                conflicts.add(key)
    return {k: v for k, v in lookup.items() if k not in conflicts}


def permitted(batch, arm, include):
    if (batch, arm) in CONTROLS:
        return True
    if arm not in TITLES[batch]:
        raise ValueError("Unexpected sample")
    return include


def matrix(root, include=False, write=False):
    if include:
        for path in [
            ROUND / "picks.json",
            HERE / "predictions.csv",
            HERE / "rank.csv",
            HERE / "weights.csv",
        ]:
            if not path.is_file():
                raise ValueError("Finish and register predictions first")
    check(root)
    meta = labels(root)
    translate = mapping(root)
    records = {1: {}, 2: {}}
    indices = {}
    names = {}
    # Same title design, two different transcript catalogues in the archive.
    coverage = {1: (185299, 164729, 34961), 2: (180869, 164819, 34933)}
    with tarfile.open(root / DATA) as archive:
        members = archive.getmembers()
        if (
            len(members) != 48
            or {f.name for f in members} != set(meta.file)
            or not all(f.isfile() for f in members)
        ):
            raise ValueError("Unexpected archive")
        for r in meta.itertuples():
            b = r.batch
            if not permitted(b, r.arm, include):
                continue
            with archive.extractfile(r.file) as f, gzip.GzipFile(fileobj=f) as stream:
                t = pd.read_csv(
                    stream,
                    sep="\t",
                    usecols=["target_id", "tpm"],
                    keep_default_na=False,
                    float_precision="round_trip",
                )
            catalogue = 2 if r.id == "GSM3264359" else b
            if catalogue not in indices:
                ids = t.target_id.copy()
                roots = ids.str.split(".", regex=False).str[0]
                if not ids.is_unique or not roots.is_unique:
                    raise ValueError("Repeated transcripts")
                group = roots.map(translate)
                good = group.notna().values
                lut, names[catalogue] = pd.factorize(group[good], sort=True)
                if (len(ids), int(good.sum()), len(names[catalogue])) != coverage[
                    catalogue
                ]:
                    raise ValueError("Unexpected transcript catalogue")
                indices[catalogue] = ids, good, lut
            reference, good, lut = indices[catalogue]
            if (
                not t.target_id.equals(reference)
                or not np.isfinite(t.tpm).all()
                or t.tpm.min() < 0
                or not 990000 < t.tpm.sum() < 1010000
            ):
                raise ValueError("Bad abundance " + r.file)
            records[catalogue][(b, r.arm, r.donor)] = np.bincount(
                lut, weights=t.tpm.values[good], minlength=len(names[catalogue])
            )
    axes = {}
    for cat, cols in names.items():
        z = pd.DataFrame(records[cat], index=cols).T
        z.index.names = ["batch", "arm", "donor"]
        if len(z) != ({1: 23, 2: 25}[cat] if include else 16):
            raise ValueError("Opening rule")
        print("catalogue", cat, z.shape, "mapped TPM", z.sum(1).min(), z.sum(1).max())
        axes[cat] = z
    batches = {2: axes[2].loc[axes[2].index.get_level_values("batch") == 2]}
    if include:
        special = axes[2].loc[axes[2].index.get_level_values("batch") == 1]
        if special.index.tolist() != [(1, "Geldanamycin", 5)]:
            raise ValueError("Changed catalogue exception")
        batches[1] = pd.concat([axes[1], special], join="inner", verify_integrity=True)
    x = np.log2(batches[2] + 1)
    reference, good, _ = indices[2]
    delta = arm(x, 2, "IL13") - arm(x, 2, "Vehicle")
    index = pd.read_csv(CORE / "direction.csv", keep_default_na=False).gene
    axis = delta.mean(axis=0).reindex(index)
    if len(axis) != 978 or not axis.index.is_unique or axis.notna().sum() < 900:
        raise ValueError("Insufficient coverage")
    save(
        HERE / "challenge.csv",
        axis.rename("il13_minus_vehicle").reset_index(),
        write and not include,
    )
    summary = {
        "mapping": len(translate),
        "transcripts": len(reference),
        "assigned": int(good.sum()),
        "symbols": len(names[2]),
        "landmarks": int(axis.notna().sum()),
        "donors": 8,
    }
    save(HERE / "coverage.json", summary, write and not include)
    if include:
        # No donor link between batches. Do not impute absent symbols as zero.
        if not set(axis.dropna().index) <= set(batches[1]):
            raise ValueError("Missing landmarks in batch 1")
        return pd.concat([batches[1], batches[2]], join="inner", verify_integrity=True)
    return batches[2]


def arm(x, batch, treat):
    y = x.xs((batch, treat), level=("batch", "arm")).sort_index()
    if y.index.tolist() != DONORS or not np.isfinite(y.values).all():
        raise ValueError("Every donor must be counted once")
    return y


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    matrix(args.root, False, args.write)

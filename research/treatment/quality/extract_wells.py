"""Link publication-quality labels to LINCS 2020 well metadata, without RNA values."""

import argparse
import gzip
import hashlib
import os
import sys
from pathlib import Path

import pandas as pd
from rdkit import rdBase

sys.path.insert(0, str(Path(os.environ["LUNG"]) / "research/treatment/lincs"))
import catalogue

INSTANCE_SHA = "2676189e8ea4a4cfdafc6c7e1b9f1776f4459ebfe4f79f6a736c3f3a732d3249"
LINES = {"LUNG": "A549", "BONE": "THP1", "NEURON": "NPC"}
COMMON = [
    "pert_id",
    "cell_iname",
    "pert_dose",
    "pert_type",
    "pert_time",
    "pert_dose_unit",
    "pert_time_unit",
    "qc_pass",
    "project_code",
]
SIG = ["sig_id", "distil_ids", "nsample"]
INST = ["sample_id", "rna_plate", "rna_well", "failure_mode"]


def read(path, expected, fields):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"Source changed: {path.name}")
    chunks = []
    for q in pd.read_csv(
        path,
        sep="\t",
        usecols=COMMON + fields,
        keep_default_na=False,
        dtype=str,
        chunksize=125000,
    ):
        keep = (
            q.cell_iname.isin(LINES.values())
            & q.pert_type.eq("trt_cp")
            & q.pert_time_unit.eq("h")
            & q.pert_dose_unit.eq("uM")
            & pd.to_numeric(q.pert_time, errors="coerce").eq(24)
        )
        t = q.loc[
            keep,
            ["pert_id", "cell_iname", "pert_dose", "qc_pass", "project_code", *fields],
        ].copy()
        t["pert_dose"] = pd.to_numeric(t.pert_dose, errors="coerce")
        chunks.append(t[t.pert_dose.gt(0) & t.pert_dose.le(10)])
    rows = pd.concat(chunks, ignore_index=True)
    if not rows.qc_pass.isin(["0", "1"]).all():
        raise ValueError("Missing quality code")
    return rows


def link(root, line, compound, signatures, instances):
    cols = ["key", "inchikey"]
    products = pd.read_csv(root / "extended/enrolled.csv", keep_default_na=False)
    cohort = products.loc[products.group.isin(["original", "added"]), cols]
    lib = cohort.merge(compound, on="inchikey", validate="1:m")
    if len(cohort) != lib.key.nunique() or not lib.pert_id.is_unique:
        raise ValueError("Parent mapping changed")
    t = signatures[signatures.cell_iname.eq(line)].merge(
        lib, on="pert_id", validate="m:1"
    )
    t["samples"] = t.distil_ids.str.split("|", regex=False)
    if (
        not t.sig_id.is_unique
        or not t.samples.str.len().eq(t.nsample.astype(int)).all()
    ):
        raise ValueError("Invalid signature membership")
    stored = pd.read_csv(
        root / "extended/signatures.csv.gz",
        keep_default_na=False,
        float_precision="round_trip",
    )
    stored = stored[stored.key.isin(cohort.key)].set_index("sig_id").sort_index()
    accepted = t[t.qc_pass.eq("1")].set_index("sig_id").sort_index()
    compare = ["key", "inchikey", "pert_id", "pert_dose"]
    pd.testing.assert_frame_equal(accepted[compare], stored[compare], check_exact=True)
    wells = instances[instances.cell_iname.eq(line)].merge(
        lib, on="pert_id", validate="m:1"
    )
    expanded = t.explode("samples").rename(
        columns={"qc_pass": "profile_pass", "samples": "sample_id"}
    )
    z = wells.merge(
        expanded[
            [
                "key",
                "pert_id",
                "pert_dose",
                "cell_iname",
                "project_code",
                "sample_id",
                "sig_id",
                "profile_pass",
            ]
        ],
        on=["key", "pert_id", "pert_dose", "cell_iname", "project_code", "sample_id"],
        how="outer",
        validate="1:1",
        indicator=True,
    )
    if z._merge.eq("right_only").any() or z.sample_id.duplicated().any():
        raise ValueError("Missing or reused sample")
    if z.rna_plate.isin(["", "-666"]).any() or z.rna_well.isin(["", "-666"]).any():
        raise ValueError("Unknown location")
    # A detection rerun of the same well is not another RNA plate.
    cols = [
        "key",
        "pert_dose",
        "pert_id",
        "project_code",
        "sig_id",
        "profile_pass",
        "sample_id",
        "rna_plate",
        "rna_well",
        "qc_pass",
        "failure_mode",
    ]
    return z[cols].sort_values(["key", "pert_dose", "sig_id", "sample_id"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("instances", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    with rdBase.BlockLogs():
        lib = catalogue.library()[["pert_id", "key"]].rename(
            columns={"key": "inchikey"}
        )
    samples = read(args.instances, INSTANCE_SHA, INST)
    sigfile = "siginfo_beta.txt"
    sigs = read(Path(os.environ["LINCS"]) / sigfile, catalogue.PINS[sigfile], SIG)
    for repo, line in LINES.items():
        root = Path(os.environ[repo]) / "research/treatment"
        joined = link(root, line, lib, sigs, samples)
        path = root / "quality/wells.csv.gz"
        data = joined.to_csv(
            index=False, float_format="%.17g", lineterminator="\n"
        ).encode()
        if args.write:
            path.write_bytes(gzip.compress(data, mtime=0))
        elif gzip.decompress(path.read_bytes()) != data:
            raise ValueError(f"Data mismatch for {line}")
        print(line, len(joined), joined.sig_id.nunique(), joined.sig_id.isna().sum())


if __name__ == "__main__":
    main()

"""Align registered parents to the public LINCS 2020 experimental metadata."""

import hashlib
import os
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem, RDLogger
from rdkit.Chem.MolStandardize import rdMolStandardize

HERE = Path(__file__).resolve().parent
PINS = {
    "geneinfo_beta.txt": "e739d06bad42ff9285c00b778e65d8999425062a3375cc7e7cdab0e7154490b5",
    "compoundinfo_beta.txt": "a71fca6de41dcc46a5063858be7e04155f3c09832c8b3fb35814f03db8d9fdff",
    "siginfo_beta.txt": "1a38d7ea2a804be79804af4a27aff9f2537af8f13d3c8af1fdc1fef780f40201",
}


def paths():
    return {
        "copd": HERE,
        "osteo": Path(os.environ["BONE"]) / "research/treatment/lincs",
        "alz": Path(os.environ["NEURON"]) / "research/treatment/lincs",
    }


def read(name, **kwargs):
    f = Path(os.environ["LINCS"]) / name
    with f.open("rb") as h:
        assert hashlib.file_digest(h, "sha256").hexdigest() == PINS[name], f
    return pd.read_csv(f, sep="\t", low_memory=False, keep_default_na=False, **kwargs)


def save(path, data, write):
    import io

    value = data.to_csv(index=False, float_format="%.11g", lineterminator="\n")
    if write:
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(value)
    else:
        assert path.read_text() == value, path
    return pd.read_csv(io.StringIO(value), keep_default_na=False, dtype=str)


def parent_key(s):
    m = Chem.MolFromSmiles(s)
    if m is None or not m.GetNumAtoms():
        return ""
    fragments = Chem.GetMolFrags(m, asMols=True)
    if len(fragments) > 1:
        # Refuse to pick among different large carbon-containing components.
        keep = [
            f
            for f in fragments
            if sum(a.GetAtomicNum() == 6 for a in f.GetAtoms()) >= 4
        ]
        if len(keep) != 1:
            return ""
        m = keep[0]
    m = rdMolStandardize.Uncharger().uncharge(m)
    return Chem.MolToInchiKey(m)


def library():
    p = read("compoundinfo_beta.txt")
    # Directly deposited keys are primary. Recompute only when salt/charge
    # separation could create a parent, or the deposited key is absent.
    RDLogger.DisableLog("rdApp.*")
    try:
        p["key"] = p.inchi_key
        other = p.canonical_smiles.str.contains(r"[.+\-]") | p.inchi_key.eq("")
        keys = {s: parent_key(s) for s in p.loc[other, "canonical_smiles"].unique()}
        p.loc[other, "key"] = p.loc[other, "canonical_smiles"].map(keys)
    finally:
        RDLogger.EnableLog("rdApp.*")
    p = p[["pert_id", "cmap_name", "key", "inchi_key"]].drop_duplicates()
    n = p.groupby("pert_id").key.transform("nunique")
    return (
        p[(n == 1) & p.key.str.fullmatch("[A-Z]{14}-[A-Z]{10}-[A-Z]")]
        .sort_values(["pert_id", "cmap_name", "inchi_key"])
        .drop_duplicates("pert_id")
    )


def align(items, lib):
    lib = lib.copy()
    lib["skeleton"] = lib.key.str[:14]
    by_full = lib.groupby("key").pert_id.agg(lambda s: "|".join(sorted(s)))
    singles = (
        lib.loc[lib.groupby("skeleton").key.transform("nunique") == 1]
        .drop_duplicates("skeleton")
        .set_index("skeleton")
        .key
    )
    b = items.copy()
    b["linked"] = b.key.where(
        b.key.isin(by_full.index), b.key.str[:14].map(singles)
    ).fillna("")
    b.loc[b.key == "", "linked"] = ""
    b["quality"] = np.select(
        [b.linked.eq(""), b.key == b.linked],
        ["missing", "exact"],
        default="connectivity",
    )
    b["pert_ids"] = b.linked.map(by_full).fillna("")
    return b


def info():
    cols = [
        "pert_type",
        "sig_id",
        "pert_id",
        "cell_iname",
        "pert_dose",
        "pert_time",
        "pert_dose_unit",
        "pert_time_unit",
        "qc_pass",
        "is_hiq",
        "nsample",
        "tas",
    ]
    meta = read("siginfo_beta.txt", usecols=cols)
    meta = meta[
        (meta.pert_type == "trt_cp")
        & (meta.pert_dose_unit == "uM")
        & (meta.pert_time_unit == "h")
    ].copy()
    assert meta.sig_id.is_unique
    for c in ["pert_dose", "pert_time", "qc_pass", "is_hiq", "nsample", "tas"]:
        meta[c] = pd.to_numeric(meta[c], errors="coerce")
    return meta


def registry(f):
    r = pd.read_csv(
        f.parent / "morphology/coverage.csv",
        dtype={"number": str},
        keep_default_na=False,
    )
    if "epigenetic" in list(r.series):
        orig = pd.read_csv(
            f.parent / "morphology/parents.csv",
            dtype={"number": str},
            keep_default_na=False,
        )
        ok = orig.loc[orig.excluded.eq(""), ["number", "series", "key"]]
        r = r.merge(ok, on=["number", "series", "key"], how="inner", validate="1:1")
    else:
        r = r[r.series.ne("comparison")].copy()
    assert r.key.ne("").all()
    r.loc[r.name.eq(""), "name"] = r.number
    return r


def census(write=False):
    lib = library()
    meta = info()
    print(len(lib), len(meta))
    for d, f in paths().items():
        items = registry(f)
        b = align(items, lib)
        k = meta.merge(lib[["pert_id", "key"]], on="pert_id", validate="m:1")
        for col, which in [
            ("n", k.pert_dose.gt(0)),
            (
                "qc",
                (k.qc_pass == 1) & k.pert_time.eq(24) & k.pert_dose.between(0.1, 20),
            ),
            (
                "hiq",
                (k.is_hiq == 1) & k.pert_time.eq(24) & k.pert_dose.between(0.1, 20),
            ),
        ]:
            b[col] = b.linked.map(k.loc[which].key.value_counts()).fillna(0).astype(int)
        save(
            f / "links.csv",
            b[
                [
                    "series",
                    "number",
                    "name",
                    "key",
                    "linked",
                    "quality",
                    "pert_ids",
                    "n",
                    "qc",
                    "hiq",
                ]
            ],
            write,
        )
        print(
            d,
            b.groupby(["series", "quality"])[["n", "qc", "hiq"]]
            .agg(lambda x: (x > 0).sum())
            .to_string(),
            flush=True,
        )


if __name__ == "__main__":
    import sys

    census("--write" in sys.argv)

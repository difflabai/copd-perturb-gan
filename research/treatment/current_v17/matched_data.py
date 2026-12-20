"""Prepare laboratory-only data. Individual donor arrays stay outside the repository."""

import argparse
import csv
import gzip
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

import airway_data as a
import matched_sources as ms
import v17
from matched_sources import ROOT

ARM = "v21-mixed"
ADD = "add"
BUD = "bud"
AZM = "azm"
KEYS = (ADD, BUD, AZM)
ARMS = ("control", "bud", "form", "bud + form")
PLAN = "85967e239127593096f0ea88fc6c1e7990048ac1"
PRIMARY = ("GSE161805", "GSE10592")
CELLS = ("GSE115830", "GSE128523")
CACHE = ("hbe", "azithromycin", "beas", "va10")
LAB = dict(zip(CACHE, (*PRIMARY, *CELLS), strict=True))
GENES = {"GPL15207": "Entrez Gene", "GPL570": "Gene ID"}


def save(file, value, check):
    a.cd.publish(ROOT / file, value, check)


def unique(tab, col):
    t = tab[tab.status.eq("Approved") & tab[col].ne("")].copy()
    t = t.loc[~t[col].duplicated(keep=False) & ~t.symbol.duplicated(keep=False)]
    return t.set_index(col, verify_integrity=True).symbol


def dictionary(name, p, lookup):
    col = GENES[name]
    with gzip.open(p, "rt") as h:
        for line in h:
            if line.strip() == "!platform_table_begin":
                break
        ann = pd.read_csv(
            h,
            sep="\t",
            usecols=["ID", col],
            dtype=str,
            keep_default_na=False,
            comment="!",
            quoting=csv.QUOTE_NONE,
        )
    ann = ann.loc[ann[col].str.fullmatch(r"\d+")]
    return ann.set_index("ID", verify_integrity=True)[col].map(lookup).dropna()


def matrix(p, n):
    with gzip.open(p, "rt") as h:
        meta = {}
        for row in csv.reader(h, delimiter="\t"):
            if not row:
                continue
            if row[0] in ("!Sample_title", "!Sample_geo_accession"):
                meta[row[0]] = row[1:]
            if row[0] == "!series_matrix_table_begin":
                break
        names = meta["!Sample_title"]
        ids = meta["!Sample_geo_accession"]
        if (
            len(names) != n
            or len(set(names)) != n
            or len(set(ids)) != n
            or len(ids) != n
        ):
            raise ValueError("Metadata")
        if n == 17:
            return dict(zip(ids, names, strict=True))
        x = pd.read_csv(
            h, sep="\t", index_col=0, comment="!", float_precision="round_trip"
        )
        if list(x) != ids or not x.index.is_unique or not np.isfinite(x).all().all():
            raise ValueError("Array identity")
        x.columns = names
        return x


def collapse(x, genes):
    y = x.loc[x.index.isin(genes.index)]
    mapping = genes.reindex(y.index)
    out = y.groupby(mapping, sort=True).mean().T
    if out.shape[1] < 15000 or not out.columns.is_unique:
        raise ValueError("Incomplete mapping")
    return out, len(y)


def hbe_title(arm, i):
    return f"pHBEC, {arm}, 6h, donor {i}"


def az_title(drug, hr, person):
    return f"HBE_{drug}{hr}_code{person}"


def az_pairs(hr):
    return (1, 2, 3, 4) if hr == 24 else (1, 2, 4)


def beas_title(arm, hr, rep):
    term = dict(zip(ARMS, ("NS", "Bud", "Form", "Bud_Form"), strict=True))[arm]
    return f"{term}_{hr}h_rep{rep}"


def platforms(sources, entrez):
    ann = dictionary("GPL15207", sources[ms.PLATFORM], entrez)
    h = [hbe_title(k, i) for k in ARMS for i in range(1, 7)]
    b = [
        beas_title(k, hour, i)
        for hour in (1, 2, 6, 18)
        for k in ARMS
        for i in range(1, 5)
    ]
    for key, names in [("hbe", h), ("beas", b)]:
        x = matrix(sources[LAB[key] + "_series_matrix.txt.gz"], len(names))
        if set(x) != set(names) or len(x) != 49395 or x.to_numpy().max() > 25:
            raise ValueError("Unexpected RMA design")
        y, n = collapse(x[names], ann)
        yield key, y, len(x), n
    names = [
        az_title(k, hour, i)
        for hour in [24, 6]
        for k in ["PBS", "AZIT"]
        for i in az_pairs(hour)
    ]
    z = matrix(sources["GSE10592_series_matrix.txt.gz"], 34)[names]
    if len(z) != 54675 or z.min().min() <= 0 or z.max().max() < 100:
        raise ValueError("Unexpected GCRMA scale")
    ann = dictionary("GPL570", sources["GPL570.annot.gz"], entrez)
    y, n = collapse(np.log2(z.clip(lower=1.0)), ann)
    yield "azithromycin", y, len(z), n


def transcripts(gtf):
    lookup = {}
    ambiguous = set()
    regex = re.compile(
        r'gene_id "(ENSG\d+)";.*?transcript_id "(ENST\d+)"; transcript_version "(\d+)";'
    )
    with gzip.open(gtf, "rt") as src:
        for row in src:
            if row.startswith("#"):
                continue
            fields = row.split("\t", 8)
            if fields[2] != "transcript":
                continue
            m = regex.search(fields[-1])
            if m:
                g, k, v = m.groups()
                token = k + "." + v
                if token in lookup and lookup[token] != g:
                    ambiguous.add(token)
                lookup[token] = g
    return pd.Series({k: g for k, g in lookup.items() if k not in ambiguous})


def va10(sources, ensembl):
    name = next(k for k in sources if k.endswith(".gtf.gz"))
    gene = transcripts(sources[name]).map(ensembl).dropna()
    meta = matrix(sources["GSE128523_series_matrix.txt.gz"], 17)
    expected = {
        f"{arm}{rep}_d{day}"
        for day in (4, 10, 22)
        for arm in ["Ctrl", "Az"]
        for rep in (1, 2, 3)
    } - {"Ctrl3_d22"}
    if set(meta.values()) != expected:
        raise ValueError("VA10 sample set")
    data = {}
    order = None
    for k, p in sorted(sources.items()):
        if not k.startswith("GSM"):
            continue
        band = k.split("_", 1)[0]
        title = meta[band]
        if k != f"{band}_{title}_kallisto_abundance.tsv.gz":
            raise ValueError("VA10 identity")
        z = (
            pd.read_csv(
                p, sep="\t", usecols=["target_id", "tpm"], float_precision="round_trip"
            )
            .set_index("target_id", verify_integrity=True)
            .tpm
        )
        if not np.isfinite(z).all() or not z.ge(0).all() or abs(z.sum() - 1e6) > 10:
            raise ValueError("Not TPM")
        if order is None:
            order = z.index
        if not z.index.equals(order):
            raise ValueError("Transcript order")
        data[title] = z
    x = pd.DataFrame(data)
    if set(x) != expected:
        raise ValueError("VA10 coverage")
    mapping = gene.reindex(x.index)
    y = x.groupby(mapping, sort=True).sum()
    if len(y) < 15000 or min(y.sum()) < 800000:
        raise ValueError("Large TPM loss")
    return "va10", np.log2(1 + y).T, len(x), mapping.notna().sum()


def sources(src, disarm, folder):
    local = {
        "GPL570.annot.gz": src / "cilia" / "GPL570.annot.gz",
        "hgnc_complete_set.txt": disarm / "hgnc_complete_set.txt",
    }
    return {
        name: ms.verify(local.get(name, ms.path(folder, name)), name)
        for name in ms.MANIFEST
    }


def digest(x):
    import hashlib

    h = hashlib.sha256()
    for v in (
        np.asarray(x.index, dtype=str),
        np.asarray(x.columns, dtype=str),
        np.ascontiguousarray(x, dtype=float),
    ):
        h.update(v.tobytes())
    return h.hexdigest()


def load(folder, key):
    r = json.loads((ROOT / "cultures.json").read_text())
    with np.load(folder / f"{key}.npz", allow_pickle=False) as d:
        t = pd.DataFrame(d["x"], index=d["rows"], columns=d["genes"])
    if digest(t) != r["matrices"][key]:
        raise ValueError("Changed source cache")
    return t


def prepare(src, disarm, folder, check):
    v17.configuration()
    files = sources(src, disarm, folder)
    h = pd.read_csv(
        files["hgnc_complete_set.txt"], sep="\t", dtype=str, keep_default_na=False
    )
    entrez = unique(h, "entrez_id")
    ensembl = unique(h, "ensembl_gene_id")
    data = {}
    rows = []
    for k, t, features, used in [*platforms(files, entrez), va10(files, ensembl)]:
        print(k, t.shape, features, used, flush=True)
        data[k] = digest(t)
        if not check:
            np.savez_compressed(
                folder / f"{k}.npz",
                x=np.asarray(t, dtype=float),
                rows=np.asarray(t.index, dtype=str),
                genes=np.asarray(t.columns, dtype=str),
            )
        rows.append(
            {
                "series": LAB[k],
                "culture": k,
                "samples": len(t),
                "features": int(features),
                "mapped": int(used),
                "symbols": len(t.columns),
            }
        )
    save("coverage.csv", pd.DataFrame(rows), check)
    files = [
        ROOT / "sources.json",
        a.HERE / "matched_data.py",
        a.HERE / "matched_sources.py",
        a.HERE / "MATCHED_PLAN.md",
    ]
    save(
        "cultures.json",
        {
            "plan": PLAN,
            "matrices": data,
            "files": {f.name: a.cd.stamp(f) for f in files},
        },
        check,
    )
    for k in CACHE:
        load(folder, k)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("src", "disarm", "folder"):
        p.add_argument(k, type=Path)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    prepare(args.src, args.disarm, args.folder, args.check)

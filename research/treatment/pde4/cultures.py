"""Only independent culture references and fixed data dictionaries. No patient outcomes."""

import argparse
import re
import sys

import numpy as np
import pandas as pd

from visits import (
    CHIP,
    DERM,
    FIB,
    GSK,
    HERE,
    MAP,
    RNO,
    TPM,
    Path,
    fields,
    info,
    save,
    source,
)

sys.path.insert(0, str(HERE.parent / "cessation"))
from smoke_inputs import annotation, directions, mapped, pp, read_matrix

RADD = "RNO add"
GADD = "GSK add 2h"
DISEASE = "oppose direct"
FIBRO = ["Roflumilast", "Rolipram", "Cilostazol", "Milrinone"]
LEVELS = [
    0.0,
    7.8,
    15.6,
    31.3,
    62.5,
    125.0,
    250.0,
    500.0,
    1000.0,
    2000.0,
    4000.0,
    8000.0,
]


def symbols(data, write):
    probe = annotation(source(data, CHIP))
    gene = (
        pd.read_csv(source(data, DERM), usecols=["ENS_Gene_ID"], dtype=str)
        .iloc[:, 0]
        .str.split(".", regex=False)
        .str[0]
    )
    repeated = gene.duplicated(keep=False)
    # Version stripping collapses 18 pseudoautosomal pairs with _PAR_Y records.
    if repeated.sum() != 36:
        raise ValueError("Unexpected pseudoautosomal matches")
    gene = gene[~repeated]
    if write:
        h = source(data, MAP)
        ent = pp.symbols(h)
        en = pd.read_csv(
            h,
            sep="\t",
            usecols=["status", "symbol", "ensembl_gene_id"],
            dtype=str,
            keep_default_na=False,
        )
        en = en[
            en.status.eq("Approved")
            & en.ensembl_gene_id.str.fullmatch("ENSG[0-9]+")
            & en.symbol.ne("")
        ]
        en = en[~en.ensembl_gene_id.duplicated(False) & ~en.symbol.duplicated(False)]
        mat = pd.concat(
            [
                ent.reindex(probe.unique()).dropna(),
                en.set_index("ensembl_gene_id").symbol.reindex(gene).dropna(),
            ]
        )
        save("symbols.csv.gz", mat.rename("gene").rename_axis("id").reset_index(), True)
    x = pd.read_csv(HERE / "symbols.csv.gz", keep_default_na=False, index_col="id").gene
    if (
        not x.index.is_unique
        or not x.index.isin(set(probe) | set(gene)).all()
        or x.eq("").any()
    ):
        raise ValueError("Ambiguous dictionary")
    return probe.map(x).dropna(), x.reindex(gene).dropna()


def logged(x, scale):
    v = x.to_numpy(float)
    if not x.index.is_unique or not x.columns.is_unique or not np.isfinite(v).all():
        raise ValueError("Nonfinite or duplicated")
    if scale == "rma" or (scale == "plier" and np.max(v) <= 100):
        return x
    if scale not in ("plier", "tpm", "count") or np.min(v) < 0:
        raise ValueError("Unknown scale")
    if scale == "count":
        total = x.sum(axis=1)
        if (total <= 0).any():
            raise ValueError("Empty library")
        x = x.div(total, axis=0) * 1e6
    return np.log2(1 + x)


def keyed(f, raw, ids):
    m = info(f)
    if (
        len(ids) != len(m)
        or not raw.index.is_unique
        or set(ids) != set(raw.index)
        or len(set(ids)) != len(m)
    ):
        raise ValueError("Incomplete expression join")
    return m, raw.loc[ids].set_axis(m.index, axis=0)


def add_on(changes, single, levels):
    if len(set(levels)) != len(levels) or not levels:
        raise ValueError("Invalid bronchodilators")
    background = changes[levels].mean(axis=1)
    combination = changes[[l + " + RNO" for l in levels]].mean(axis=1)
    return (
        combination - background,
        changes[single] - changes["Vehicle"],
        background - changes["Vehicle"],
    )


def rno(data):
    f = fields(source(data, RNO))
    values = pd.read_csv(
        source(data, TPM), index_col=0, sep="\t", keep_default_na=False
    )
    if not np.array_equal(values.index, np.arange(1, len(values) + 1)):
        raise ValueError("Index")
    raw = values.set_index("HGNC", verify_integrity=True).T
    m, x = keyed(f, raw, f["description"][0])
    assert x.shape == (28, 16350) and (m.treatment.value_counts() == 4).all()
    x = logged(x, "tpm")
    avg = x.groupby(m.treatment).mean().T
    levels = ["Salmeterol 0.3 nM", "Salmeterol 0.5 nM"]
    contrast, solo, lab = add_on(avg, "Roflumilast N-oxide (RNO)", levels)
    out = {RADD: contrast, "RNO alone": solo, "Salmeterol": lab}
    for l in levels:
        out["RNO added to " + l] = avg[l + " + RNO"] - avg[l]
    return pd.DataFrame(out)


def gsk(data, dictionary):
    meta, raw = read_matrix(source(data, GSK), 54675, 64)
    m = info(meta)
    assert (
        raw.index.equals(m.index)
        and m.treatment.nunique() == 16
        and (m.treatment.value_counts() == 4).all()
    )
    x = mapped(logged(raw, "plier"), dictionary)
    avg = x.groupby(m.treatment).mean().T
    out = {}
    for t in ["1h", "2h", "6h", "18h"]:
        active, lab, both, vehicle = [
            avg[a + " " + t]
            for a in ("GSK 256066", "Indacaterol", "Ind+GSK", "Vehicle")
        ]
        out.update(
            {
                "GSK add " + t: both - lab,
                "GSK alone " + t: active - vehicle,
                "Indacaterol " + t: lab - vehicle,
            }
        )
    return pd.DataFrame(out)


def cos(a, b):
    x = np.asarray(a, dtype=float)
    y = np.asarray(b, dtype=float)
    if x.shape != y.shape:
        raise ValueError("Mismatched contrast")
    x = x - x.mean()
    y = y - y.mean()
    d = np.linalg.norm(x) * np.linalg.norm(y)
    return np.nan if d <= 1e-12 else (x @ y) / d


def parsing(f):
    m = info(f)
    libraries = [s.removeprefix("Library name: ") for s in f["description"][0]]
    titles = f["title"][0]
    rows = []
    for accession, title, library in zip(m.index, titles, libraries, strict=True):
        a, c, r = re.fullmatch(r"(\w+) ([\d.]+) nM replicate (\d+)", title).groups()
        if (
            a not in FIBRO
            or float(c) not in LEVELS
            or m.at[accession, "treatment"] != title.split(" replicate")[0]
            or library != f"{a}_{c}_R{r}"
        ):
            raise ValueError("Unexpected label " + title + " " + library)
        rows.append(
            {
                "accession": accession,
                "drug": a,
                "nm": float(c),
                "rep": int(r),
                "library": library,
            }
        )
    idx = pd.DataFrame(rows).set_index("accession", verify_integrity=True)
    if idx.duplicated(["drug", "nm", "rep"]).any() or idx.library.duplicated().any():
        raise ValueError("Duplicate label")
    return idx


def fibro(data, lookup):
    meta = fields(source(data, FIB))
    idx = parsing(meta)
    raw = pd.read_csv(source(data, DERM), index_col="ENS_Gene_ID").T
    _, x = keyed(meta, raw, idx.library.tolist())
    assert x.shape == (199, 19988) and x.index.equals(idx.index)
    vals = logged(x, "count")
    vals.columns = vals.columns.str.split(".", regex=False).str[0]
    vals = vals.loc[:, ~vals.columns.duplicated(keep=False)]
    y = mapped(vals, lookup)
    rows = []
    effects = {}
    for drug in FIBRO:
        g = idx[idx.drug == drug]
        assert sorted(g.nm.unique()) == LEVELS

        def means(j):
            return y.loc[j.index].groupby(j.nm).mean().reindex(LEVELS)

        allrows = means(g)
        odd, even = [means(g[g.rep % 2 == s]) for s in (1, 0)]

        def sub(z, c):
            return z.loc[c] - z.loc[0]

        for nm in LEVELS[1:]:
            u = sub(allrows, nm)
            v = sub(odd, nm)
            w = sub(even, nm)
            summary = g[g.nm.eq(nm)]
            rows.append(
                {
                    "drug": drug,
                    "nM": nm,
                    "profiles": len(summary),
                    "vehicle": g.nm.eq(0).sum(),
                    "odd": (summary.rep % 2).sum(),
                    "even": (summary.rep % 2 == 0).sum(),
                    "rms": np.mean(u**2) ** 0.5,
                    "replicate_cosine": cos(v, w),
                }
            )
        selected = allrows.loc[LEVELS[1:9]]
        assert selected.index[-1] == 1000 and len(selected) == 8
        effects["Skin " + drug] = selected.mean(axis=0) - allrows.loc[0]
    return pd.DataFrame(effects), pd.DataFrame(rows)


def build(data, rebuild, write):
    probe, lookup = symbols(data, rebuild)
    a = rno(data)
    b = gsk(data, probe)
    c, repeats = fibro(data, lookup)
    d, land = directions()
    d = -d.add_prefix("oppose ")
    tables = {"RNO": a, "GSK": b, "skin": c, "disease": d}
    coverage = []
    for study, t in tables.items():
        assert t.index.is_unique and t.columns.is_unique and np.isfinite(t.values).all()
        coverage.append(
            {
                "source": study,
                "genes": len(t),
                "directions": t.shape[1],
                "basal_landmarks": len(t.index.intersection(land)),
            }
        )
    allx = pd.concat(tables.values(), axis=1, verify_integrity=True).sort_index()
    pairwise = []
    for i, n in enumerate(allx):
        for o in list(allx)[:i]:
            pair = allx[[o, n]].dropna()
            pairwise.append(
                {"a": o, "b": n, "genes": len(pair), "cosine": cos(pair[o], pair[n])}
            )
    save("references.csv.gz", allx.rename_axis("gene").reset_index(), write)
    save("culture_coverage.csv", pd.DataFrame(coverage), write)
    save("replicates.csv", repeats, write)
    save("similarity.csv", pd.DataFrame(pairwise), write)
    print(pd.DataFrame(coverage).to_string(index=False))
    print(pd.DataFrame(pairwise).query("a==@RADD and b==@GADD").to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("data", type=Path)
    p.add_argument("--write", action="store_true")
    p.add_argument("--rebuild", action="store_true")
    a = p.parse_args()
    build(a.data, a.rebuild, a.write)

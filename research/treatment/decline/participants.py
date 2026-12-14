"""Anonymous analysis matrices for baseline airway expression and subsequent FEV1 slope."""

import argparse
import csv
import gzip
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
GEO = "GSE37147_series_matrix.txt.gz"
HGNC = "hgnc_complete_set.txt"
GEO_SHA = "135b81b43126a19fb3ef47d8afd74b9a488e80a9ce5dd5daed30260d339f48e9"
HGNC_SHA = "806c55f9a3527fe220c9d99846677181534529f1231c76e97c015eaa51b96eed"
TARGETS = ["FFAR4", "FFAR1", "HDAC6", "EPHX2", "SSTR2", "GPR35", "CDKN1A", "TP53"]
MARKERS = [
    "HOXA1",
    "HOXB2",
    "VGLL1",
    "ELF3",
    "ELF5",
    "GRHL1",
    "WNT5A",
    "TP63",
    "FOXJ1",
    "MUC5AC",
    "MUC5B",
]


def publish(tables, write):
    for key, t in tables.items():
        f = HERE / (key + ".csv")
        if write:
            t.to_csv(f, index=False, float_format="%.10g")
        else:
            pd.testing.assert_frame_equal(
                t.reset_index(drop=True),
                pd.read_csv(f),
                check_dtype=False,
                rtol=1e-7,
                atol=1e-8,
            )


def symbols(source):
    if source is not None:
        assert hashlib.sha256(source.read_bytes()).hexdigest() == HGNC_SHA
        h = pd.read_csv(
            source,
            sep="\t",
            usecols=["entrez_id", "symbol", "status"],
            dtype=str,
            keep_default_na=False,
        )
        eligible = (
            h.status.eq("Approved")
            & h.entrez_id.str.fullmatch(r"\d+")
            & h.symbol.ne("")
        )
        h = h.loc[eligible, ["entrez_id", "symbol"]]
        h = h[~h.entrez_id.duplicated(False) & ~h.symbol.duplicated(False)]
        return pd.Series(h.symbol.values, index=h.entrez_id + "_at", name="symbol")
    ref = pd.read_csv(
        HERE / "mapping.csv", index_col="probe", dtype=str, keep_default_na=False
    )
    assert ref.index.is_unique and ref.symbol.is_unique
    return ref.symbol


def arrays(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == GEO_SHA
    with gzip.open(path, "rt") as f:
        t = {}
        names = None
        for r in csv.reader(f, delimiter="\t"):
            if not r:
                continue
            if r[0] == "!Sample_geo_accession":
                names = r[1:]
            if r[0] == "!Sample_characteristics_ch1":
                k = r[1].split(": ", 1)[0]
                assert k not in t and all(s.startswith(k + ": ") for s in r[1:])
                t[k] = [s[len(k) + 2 :] for s in r[1:]]
            if r[0] == "!series_matrix_table_begin":
                break
        x = pd.read_csv(f, sep="\t", index_col=0, comment="!")
    assert x.shape == (19793, 269) and x.index.is_unique and list(x) == names
    d = pd.DataFrame(t, index=names).replace("NA", np.nan)
    d = d.loc[d["change in fev1"].notna()]
    assert len(d) == 134 and d["patient number"].nunique() == len(d)
    assert d["used in analysis"].eq("yes").all()
    x = x.loc[:, d.index].T.reset_index(drop=True)
    assert np.isfinite(x.values).all() and (x.columns.str.match(r"^\d+_at$")).all()
    d = d.reset_index(drop=True)
    y = d["change in fev1"].astype(float).values * 1000.0
    c = d[["age (years)", "fev1%", "fev1/fvc", "pack years"]].astype(float).copy()
    c.columns = ["age", "fev1_pct", "ratio", "pack_years"]
    for col, val, name in [
        ("Sex", "M", "male"),
        ("copd", "yes", "copd"),
        ("smoking status", "current smoker (CS)", "current"),
        ("history of asthma", "yes", "asthma"),
        ("inhaled medications", "yes", "inhaler"),
    ]:
        assert d[col].notna().all() and d[col].nunique() == 2 and val in set(d[col])
        c[name] = d[col].eq(val).astype(float)
    assert c.isna().sum().sum() == c.pack_years.isna().sum() == 8
    assert (c.male.sum(), c.copd.sum(), c.current.sum(), c.inhaler.sum()) == (
        75,
        49,
        59,
        20,
    )
    np.testing.assert_allclose(
        [y.mean(), y.std(ddof=1), c.fev1_pct.mean()], [-33.72, 47.78, 82.16], atol=0.005
    )
    return x, c, y


def scores(x):
    out = {}
    checks = []
    for area, folder in [("at2", "current_v17"), ("basal", "basal")]:
        root = HERE.parent / folder
        original = pd.read_csv(root / "directions.csv", index_col="gene")
        separate = pd.read_csv(root / "independent_directions.csv", index_col="gene")
        for tag, genes in [
            ("empirical", original.filter(regex=r"-empirical$")),
            ("alternating", original.filter(regex=r"-(22|251)$")),
            ("separate", separate),
        ]:
            v = genes.mean(axis=1)
            v = v[v != 0]
            assert v.index.is_unique
            u = v.reindex(x.columns, fill_value=0.0)
            key = area + "_" + tag
            assert (u != 0).sum() > 0 and np.isfinite(u.values).all()
            out[key] = x.to_numpy() @ u.values
            checks.append(
                {
                    "panel": key,
                    "source": len(v),
                    "shared": int((u != 0).sum()),
                    "norm_fraction": np.linalg.norm(u) / np.linalg.norm(v),
                }
            )
    return pd.DataFrame(out), pd.DataFrame(checks)


def load(folder, rebuild=False):
    x, c, y = arrays(folder / GEO)
    ref = symbols(folder / HGNC if rebuild else None)
    ref = ref.reindex(x.columns).dropna()
    mapping = ref.rename_axis("probe").reset_index()
    x = x.loc[:, ref.index].set_axis(ref.to_numpy(), axis=1)
    assert x.shape[1] > 15000 and x.columns.is_unique
    p, coverage = scores(x)
    summary = []
    for sample, idx in groups(c).items():
        a = c.loc[idx].assign(fev1_ml_year=y[idx])
        r = (
            a.agg(["count", "mean", "std", "min", "max"])
            .T.rename_axis("field")
            .reset_index()
        )
        summary.append(r.assign(sample=sample, n=len(a)))
    panels = []
    for tag, s in [("targets", TARGETS), ("markers", MARKERS)]:
        for g in s:
            panels.append({"panel": tag, "gene": g, "available": g in x.columns})
    return (
        x,
        c,
        y,
        p,
        {
            "coverage": coverage,
            "mapping": mapping,
            "sample": pd.concat(summary, ignore_index=True),
            "panels": pd.DataFrame(panels),
        },
    )


def groups(c):
    has = c.copd.to_numpy() == 1
    now = c.current.to_numpy() == 1
    return {
        "all": np.ones(len(c), bool),
        "copd": has,
        "without_copd": ~has,
        "current": now,
        "former": ~now,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument(
        "--write",
        action="store_true",
        help="Regenerate the probe dictionary from the specified HGNC snapshot",
    )
    args = parser.parse_args()
    x, c, y, p, tables = load(args.folder, args.write)
    print(x.shape, tables["coverage"].round(3).to_string(index=False))
    print("missing", tables["panels"].query("~available").gene.tolist())
    publish(tables, args.write)

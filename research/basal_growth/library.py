"""Pair compounds by name without using either assay's numerical outcomes."""

import argparse
import hashlib
import re
import unicodedata
from pathlib import Path
from urllib.request import urlopen

import pandas as pd
from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
URL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC12045047.1/joces-138-263487-TableS2.xlsx"
SHA256 = "5af0b1a07ccc12df5507c071bb1b0b1ee1c8106402d749ba28ff14336136afad"
SUFFIX = re.compile(
    r"\s+(?:(?:mono|di|tri|hemi)?hydrate|(?:di|tri)?hydrochloride|hydrobromide|mesylate|mesilate|maleate|citrate|tartrate|fumarate|besylate|sodium|potassium|calcium)(?: salt)?$"
)
# International and US nonproprietary names. Esters and stereoisomers retain their labels.
ALIASES = {"glibenclamide": "glyburide"}


def key(name):
    return " ".join(unicodedata.normalize("NFKC", name).lower().split())


def parent(name):
    value = key(name)
    while (base := SUFFIX.sub("", value)) != value:
        value = base
    return ALIASES.get(value, value)


def source(cache, donor=None):
    cache.mkdir(exist_ok=True, parents=True)
    path = cache / "screen.xlsx"
    raw = path.read_bytes() if path.exists() else urlopen(URL, timeout=35).read()
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("Unexpected source workbook")
    if not path.exists():
        path.write_bytes(raw)
    w = load_workbook(path, read_only=True, data_only=True)
    names = []
    for row in w["PCL"].iter_rows(min_row=2, max_col=4 if donor is None else 5):
        library, label, specimen, dose = [c.value for c in row[:4]]
        assert library == "Prestwick Chemical Library" and dose == 5
        specimen = "1" if specimen == 1 else str(specimen)
        assert specimen in {"1", "2a"}
        if donor is None or donor == specimen:
            values = [label, specimen]
            if donor is not None:
                values.append(float(row[4].value))
            names.append(values)
    w.close()
    cols = ["entry", "donor"] if donor is None else ["entry", "donor", "z"]
    d = (
        pd.DataFrame(names, columns=cols)
        .sort_values(["entry", "donor"])
        .reset_index(drop=True)
    )
    assert (
        len(d) == 1277 * (2 if donor is None else 1)
        and not d.duplicated(["entry", "donor"]).any()
    )
    if donor is None:
        assert d.groupby("entry").size().eq(2).all()
    return d


def matches(cache):
    catalog = pd.read_csv(ROOT / "data/expanded_compounds.csv").drug.tolist()
    assert len(set(catalog)) == 355
    exact = {key(n): n for n in catalog}
    byparent = {}
    for n in catalog:
        byparent.setdefault(parent(n), []).append(n)
    rows = []
    for entry in sorted(source(cache).entry.unique()):
        k = key(entry)
        possible = byparent.get(parent(entry), [])
        if k in exact:
            drug, rule = exact[k], "exact"
        elif len(possible) == 1:
            drug, rule = (
                possible[0],
                "alias"
                if parent(entry) != SUFFIX.sub("", k) and k in ALIASES
                else "parent",
            )
        else:
            drug, rule = None, "ambiguous" if possible else "unmatched"
        rows.append((entry, drug, rule))
    return pd.DataFrame(rows, columns=["entry", "drug", "match"])


def ranking_inputs():
    f = (
        pd.read_csv(ROOT / "research/alveolar_donor_transfer/drug_forecasts.csv")
        .query("stage=='screen'")
        .set_index("drug")
    )
    d = pd.read_csv(ROOT / "results/expanded/screen_ranks.csv").set_index("drug")
    assert len(f) == 355 and f.index.is_unique and set(d.index) == set(f.index)
    a549 = d[["measured_A549_primary", "measured_A549_GSE171541"]].min(
        axis=1, skipna=False
    )
    return (
        f[["primary", "challenger", "empirical"]].join(d.worst_human).assign(a549=a549)
    )


def write_table(name, df, write):
    text = df.to_csv(index=False, float_format="%.12g", lineterminator="\n")
    path = HERE / name
    if write:
        path.write_text(text)
    elif path.read_text() != text:
        raise AssertionError(name)


def identity(cache, write):
    m = matches(cache)
    write_table("identity.csv", m, write)
    f = ranking_inputs().join(
        m.dropna().groupby("drug").size().rename("matched_entries"), how="left"
    )
    f["matched_entries"] = f.matched_entries.fillna(0).astype(int)
    write_table("coverage.csv", f.sort_index().reset_index(), write)
    print(
        m.match.value_counts().to_dict(),
        "matched compounds",
        int(f.matched_entries.gt(0).sum()),
        "with A549",
        int((f.matched_entries.gt(0) & f.a549.notna()).sum()),
    )


def paired(cache, donor, match):
    s = source(cache, donor)
    return (
        s.merge(match.dropna(subset=["drug"]), on="entry", validate="one_to_one")
        .groupby("drug")
        .z.median()
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    identity(a.cache, a.write)

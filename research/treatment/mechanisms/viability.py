"""Cross-screen complication. Could loss of cancer cells masquerade as a useful shift?"""

import argparse

import pandas as pd
from rdkit import RDLogger

from enrol import CACHE, PROJECTS, catalogue, loaded, place, save

# isort: off
from resources import sha
# isort: on

FILES = {
    "00": "309310719fd96580d8f211ca12d501f6624c245b268aa29d8a5286b411f0c63f",
    "15": "d649f207a437c9e9910572c5023d02f68a77c946f6e972c998b057160a3505e6",
    "18": "c17174f48264fea0adb3eb4b2b1f2daf61b83999b0db6e4965338e3bd6a9fde2",
}


def local(k):
    path = CACHE / ("prism" + k)
    if sha(path) != FILES[k]:
        raise ValueError("Unexpected PRISM file")
    return path


def resolve_field(raw):
    # Column metadata can list a SMILES once per replicate. One column remains one observation.
    entries = [s.strip() for s in raw.split(",")]
    unique = set(entries)
    if "" in unique or "NA" in unique:
        return "", "missing"
    keys = {catalogue.parent_key(s) for s in unique}
    if "" in keys:
        return "", "unreadable"
    if len(keys) != 1:
        return "", "conflicting"
    if len(entries) == 1:
        status = "single"
    elif len(unique) == 1:
        status = "exact repeat"
    else:
        status = "same standardized parent"
    return keys.pop(), status


def coverage():
    local("00")
    cells = pd.read_csv(local("18"))
    if not cells.row_name.is_unique:
        raise ValueError("Repeated lines")
    m = pd.read_csv(local("15"), keep_default_na=False)
    if not m.column_name.is_unique:
        raise ValueError("Repeated drugs")
    p = m[m.dose.between(2, 3) & m.smiles.ne("")].copy()
    RDLogger.DisableLog("rdApp.*")
    try:
        p["inchikey"], p["parse"] = zip(*p.smiles.map(resolve_field), strict=True)
    finally:
        RDLogger.EnableLog("rdApp.*")
    return p, cells


def match(p, panel):
    return (
        panel[["key", "name", "inchikey", "test"]]
        .merge(
            p[["inchikey", "column_name", "dose", "name"]].rename(
                columns={"name": "prism_name"}
            ),
            on="inchikey",
            validate="1:m",
        )
        .sort_values(["key", "column_name"])
    )


def main(write):
    raw, cells = coverage()
    counts = raw.groupby("parse", sort=True).size().rename("columns").reset_index()
    save(place("copd") / "structure_fields.csv", counts, write)
    p = raw[raw.inchikey.ne("")].copy()
    reasons = p.set_index("column_name", verify_integrity=True)["parse"]
    print(p.shape, len(cells), p.dose.describe())
    for d in PROJECTS:
        r = match(p, loaded(d))
        r["parse"] = r.column_name.map(reasons)
        if r["parse"].isna().any() or not r.column_name.is_unique:
            raise ValueError("Ambiguous exposure")
        save(place(d) / "viability_links.csv", r, write)
        print(d, r.groupby("test").key.nunique().to_dict())


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    main(cli.parse_args().write)

"""Audit name links, then keep old identical prompts or score a new drug."""

import argparse
import sys

from rdkit import RDLogger

from source import ROOT, emit, read

sys.path.insert(0, str(ROOT / "wider_tests"))
import confirm
from roster import chemistry


def assemble(links):
    previous = read("../wider_tests/compounds.csv")
    checked = read("../wider_tests/identity.csv")
    old = previous.set_index("code")
    blocked = set(checked.loc[~checked.strict, "key"])
    lib = read("../extended/enrolled.csv").set_index("inchikey")
    p = read("../parent_levels/current.csv").set_index("key")
    v = links.copy()
    v["earlier_key"] = v.name.map(old.key).fillna("")
    v["earlier"] = v.earlier_key.ne("")
    v["used"] = v.key.ne("")
    v["reason"] = v.status
    for a, reason in [
        (v.earlier & v.key.ne("") & v.earlier_key.ne(v.key), "earlier key differs"),
        (v.key.map(lib.key).map(p.gap).eq("material"), "earlier material hold"),
        (v.key.isin(blocked) | v.earlier_key.isin(blocked), "earlier identity hold"),
        (v.name.str.casefold() == "cefotetan", "cefotetan hold"),
    ]:
        v.loc[a, ["used", "reason"]] = [False, reason]
    x = (
        v[v.used]
        .groupby("key", sort=True)
        .agg(
            label=("name", "first"),
            smiles=("verified_smiles", "first"),
            two_sources=("two_sources", "all"),
            repeat_labels=("name", "size"),
            code=("location", "|".join),
        )
        .reset_index()
    )
    z = previous.set_index("key")
    x["previous"] = x.key.isin(z.index)
    x["name"] = x.key.map(z.name).fillna(x.label)
    x["smiles"] = x.key.map(z.smiles).fillna(x.smiles)
    x["um"] = 5
    x["test"] = True
    x["external_id"] = x.key.map(lib.key).fillna("")
    x["listed"] = x.key.map(lib.group).isin(["added", "original"])
    x["verified"] = x.listed & x.two_sources
    x["family"] = chemistry(x)[1]
    v["family"] = v.key.map(x.set_index("key").family).where(v.used, "")
    if not x.loc[x.listed, "external_id"].isin(p.index).all():
        raise ValueError("Product link")
    return v, x


def run(check=False):
    RDLogger.DisableLog("rdApp.*")
    t = read("mapping.csv")
    u = read("pubchem.csv.gz", dtype={"cid": str})
    if set(t.name) != set(u.name):
        raise ValueError("Incomplete source")
    z, x = assemble(confirm.match(t, u))
    emit("identity.csv", z, check)
    emit("compounds.csv", x, check)
    print(z.reason.value_counts().to_dict())
    print(
        len(z),
        int(z.used.sum()),
        len(x),
        x.family.nunique(),
        x[["two_sources", "previous", "listed", "verified"]].sum().to_dict(),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    run(p.parse_args().check)

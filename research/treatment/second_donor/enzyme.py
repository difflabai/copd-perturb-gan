"""Check biochemical reporter interference separately from the growth experiment."""

import argparse
import csv
import gzip
import sys
from pathlib import Path

import pandas as pd
from rdkit import Chem, rdBase

from salts import fragment
from source import ROOT, emit, read, stamp

sys.path.insert(0, str(ROOT / "original_screens"))
import identifiers
import obtain
import structures

PINS = {
    411: "9dc90c61bc70e09e5a3fa7ae2259cb78697983876d891170efe4583e4a00e161",
    1224835: "9b926d43fbb754375090471452461b4c82a3bdbb1aa9a98600eef3fcff4afc68",
}


def extract(folder, check=False):
    keys = {}
    with (folder / "sample.tsv").open() as f:
        for cid, _, k in csv.reader(f, delimiter="\t"):
            if cid in keys:
                raise ValueError("Repeated CID")
            keys[cid] = k
    if len(keys) != 78278:
        raise ValueError("Incomplete structure check")
    t = read("identity.csv")
    wanted = (
        set(t[t.used].key) | set(read("multiple.csv").key) | (set(t.dictionary) - {""})
    )
    raw = set(t.pubchem)
    wanted.update(s for a in raw for s in a.split("|") if s)
    # Retain all form alternatives for the 15 fresh-supply outcomes.
    q = read("mapping.csv")
    for g in q[q.name.isin(read("../growth/observed.csv").entry)].itertuples():
        wanted.update(s for s in (g.possible_keys + "|" + g.exact_keys).split("|") if s)
    data = []
    counts = []
    cache = {}
    for aid, h in PINS.items():
        p = folder / f"{aid}.csv.gz"
        if stamp(p) != h:
            raise ValueError("Different download")
        stats = {
            "aid": aid,
            "rows": 0,
            "missing": 0,
            "disagreement": 0,
            "complex": 0,
            "linked": 0,
        }
        with gzip.open(p, "rt") as f, rdBase.BlockLogs():
            r = csv.reader(f)
            header = next(r)
            if [header[j] for j in [1, 2, 3, 4]] != [
                "PUBCHEM_SID",
                "PUBCHEM_CID",
                "PUBCHEM_EXT_DATASOURCE_SMILES",
                "PUBCHEM_ACTIVITY_OUTCOME",
            ]:
                raise ValueError("Fields")
            reps = [j for j, k in enumerate(header) if k.startswith("Phenotype")]
            if len(reps) != {411: 1, 1224835: 51}[aid] or any(
                header[j + 1] != header[j].replace("Phenotype", "Potency") for j in reps
            ):
                raise ValueError("Replicate columns")
            for row in r:
                if (
                    row
                    and row[0] == "RESULT_UNIT"
                    and any(row[j + 1] != "MICROMOLAR" for j in reps)
                ):
                    raise ValueError("Units")
                if not row or not row[0].isdigit():
                    continue
                stats["rows"] += 1
                tag, sid, cid, smi, outcome = row[:5]
                if not smi or not cid:
                    stats["missing"] += 1
                    continue
                # Full submitted structure must agree with the public registry.
                if smi not in cache:
                    m = Chem.MolFromSmiles(smi)
                    if m is None:
                        cache[smi] = ("", "", 0)
                    else:
                        cache[smi] = (Chem.MolToInchiKey(m), *fragment(m))
                k, parent, n = cache[smi]
                if not k or k != keys[cid]:
                    stats["disagreement"] += 1
                    continue
                if not parent:
                    stats["complex"] += 1
                    continue
                if parent not in wanted:
                    continue
                stats["linked"] += 1
                pairs = [(row[j], row[j + 1]) for j in reps if row[j] or row[j + 1]]
                pot = [
                    float(v)
                    for k, v in pairs
                    if k == "Inhibitor" and v and float(v) > 0
                ]
                ph = (
                    "Inhibitor"
                    if any(k == "Inhibitor" for k, v in pairs)
                    else pairs[0][0]
                    if pairs
                    else ""
                )
                data.append(
                    {
                        "aid": aid,
                        "row": tag,
                        "sid": sid,
                        "cid": cid,
                        "submitted": smi,
                        "registered": k,
                        "key": parent,
                        "copies": n,
                        "exact": parent == k,
                        "outcome": outcome,
                        "phenotype": ph,
                        "potency_um": min(pot) if pot else "",
                        "replicates": len(pairs),
                        "details": "|".join(f"{k}:{v}" for k, v in pairs),
                        "all_inhibitors": bool(pairs)
                        and all(k == "Inhibitor" for k, v in pairs),
                    }
                )
        counts.append(stats)
    emit("enzyme_sources.csv", pd.DataFrame(counts), check)
    emit("enzyme_rows.csv", pd.DataFrame(data), check)


def judge(v):
    if v.empty:
        return "not covered"
    active = v.outcome.eq("Active") & v.phenotype.eq("Inhibitor")
    inactive = v.outcome.eq("Inactive")
    z = pd.to_numeric(v.potency_um, errors="coerce")
    if active.any() and inactive.any():
        return "conflicting calls"
    if (active & z.gt(0) & z.le(10)).any():
        return "potential interference"
    if active.any():
        return "active at another or unknown level"
    if inactive.all():
        return "inactive"
    return "inconclusive"


def summarize(check=False):
    t = read("identity.csv")
    more = read("multiple.csv").set_index("entry")
    q = t.set_index("name")
    linked = q.key.where(q.used, "")
    key = linked.mask(q.index.isin(more.index), more.key.reindex(q.index))
    if not key.index.is_unique:
        raise ValueError("Unbalanced entries")
    raw = read("enzyme_rows.csv")
    records = []
    for name, k in key.items():
        a = raw[raw.key.eq(k)]
        active = a.outcome.eq("Active") & a.phenotype.eq("Inhibitor")
        v = pd.to_numeric(a.potency_um, errors="coerce")
        records.append(
            {
                "entry": name,
                "key": k,
                "basis": "main"
                if q.at[name, "used"]
                else "salt copies"
                if k
                else "unresolved",
                "n": len(a),
                "exact": int(a.exact.sum()),
                "tests": a.aid.nunique(),
                "active": int(active.sum()),
                "inactive": int(a.outcome.eq("Inactive").sum()),
                "inconclusive": int(a.outcome.eq("Inconclusive").sum()),
                "at_ten": bool((active & v.gt(0) & v.le(10)).any()),
                "minimum_um": v[active & v.gt(0)].min(),
                "call": judge(a) if k else "identity unresolved",
                "strict": judge(a[a.exact]) if k else "identity unresolved",
            }
        )
    s = pd.DataFrame(records)
    z = read("paired.csv", na_values=[""])
    df = z[
        ["entry", "both", "repurchase_increased_growth", "increased_bronchosphere_area"]
    ].merge(s, on="entry", validate="1:1")
    if len(df) != 1277:
        raise ValueError("Lost readings")
    emit("enzyme.csv", df, check)
    emit("fresh_enzyme.csv", df[df.repurchase_increased_growth.notna()], check)
    print(df.call.value_counts().to_dict(), int(df.at_ten.sum()), int(df.both.sum()))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--cache", type=Path)
    p.add_argument("--table", type=Path)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    if a.table:
        if not a.cache:
            p.error("Select a source cache")
        obtain.collect(a.cache, list(PINS))
        identifiers.run(a.cache, a.cache, list(PINS))
        structures.keep(a.table, a.cache)
    if a.cache:
        extract(a.cache, a.check)
    summarize(a.check)

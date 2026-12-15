"""Lock an external A549 sample panel and comparisons without reading expression outcomes."""

import argparse
import ast
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PICKS = ROOT.parent / "rounds/2026-12-15-products/picks.json"
BASE = "https://huggingface.co/datasets/tahoebio/Tahoe-100M/resolve/349e2a55f5538a3e73b32a06c6bdd8e9e87011e8/"
GROWTH = "209e65bd0d47009771c9a29159058c862d845e61eb5ce907b6fe2a83dd98a867"
DOSES = ("plate", "drug", "dose")
METHOD = "Measured at 10 µM"


def read(file):
    return pd.read_csv(
        HERE / file, float_precision="round_trip", keep_default_na=False, na_values=[""]
    )


def check_hash(file, expected):
    with file.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"Input changed {file}")


def verify(manifest="SHA256SUMS"):
    for row in (HERE / manifest).read_text().splitlines():
        h, file = row.split()
        check_hash(HERE / file, h)


def write(frame, name, check):
    data = frame.to_csv(index=False, lineterminator="\n", float_format="%.15g").encode()
    path = HERE / name
    if check:
        if path.read_bytes() != data:
            raise ValueError(f"Difference in {name}")
    else:
        path.write_bytes(data)


def files(cache, download=False):
    from urllib.request import urlretrieve

    out = {}
    for r in read("files.csv").itertuples():
        name = Path(r.path).name
        file = cache / (
            f"fragment{int(name[6:11])}.parquet" if name.startswith("train-") else name
        )
        if download and not file.exists():
            cache.mkdir(parents=True, exist_ok=True)
            urlretrieve(BASE + r.path, file)
        check_hash(file, r.sha256)
        assert file.stat().st_size == r.size
        out[name] = file
    return out


def products(data):
    from rdkit import Chem, rdBase

    sys.path.insert(0, str(ROOT / "lincs"))
    from catalogue import parent_key

    drugs = pd.read_parquet(data["drug_metadata.parquet"])[
        ["drug", "pubchem_cid", "canonical_smiles"]
    ]
    drugs.drug = drugs.drug.str.strip()
    pc = read("pubchem.csv")
    assert set(pc.CID) == set(drugs.pubchem_cid.dropna()) and pc.CID.is_unique
    with rdBase.BlockLogs():
        assert all(
            Chem.MolToInchiKey(Chem.MolFromSmiles(r.SMILES)) == r.InChIKey
            for r in pc.itertuples()
        )
        pc["parent"] = pc.SMILES.map(parent_key)
        drugs["deposited"] = drugs.canonical_smiles.fillna("").map(parent_key)
    a = drugs.merge(
        pc, how="left", left_on="pubchem_cid", right_on="CID", validate="m:1"
    )
    roster = read("../extended/enrolled.csv")
    names = roster[roster.group.isin(["original", "added"])][
        ["name", "key", "inchikey", "peak_2"]
    ]
    panel = names.merge(
        read("../common_levels/current.csv"), on=["name", "key"], validate="1:1"
    )
    assert len(panel) == 529 and panel.inchikey.is_unique
    a = a.merge(
        panel[["key", "name", "inchikey"]],
        how="left",
        left_on="parent",
        right_on="inchikey",
        validate="m:1",
    )
    a["identity"] = np.select(
        [
            a.drug.str.contains("%|/", regex=True),
            a.parent.isna() | a.parent.eq(""),
            a.parent.str[:14].ne(a.deposited.str[:14]),
            a.parent.eq(a.deposited),
            a.deposited.str.contains("-UHFFFAOYSA-", na=False),
        ],
        ["mixture", "no parent", "conflict", "full in both", "stereo from CID"],
        default="conflict",
    )
    a["use"] = (
        a.key.notna() & a.identity.isin(["full in both", "stereo from CID"])
    ).astype(int)
    assert a.drug.is_unique and len(a) == 379
    return a[
        [
            "drug",
            "CID",
            "Title",
            "deposited",
            "parent",
            "identity",
            "key",
            "name",
            "use",
        ]
    ], panel


def manifest(data):
    """Read only identifiers and cell counts from the differential expression files."""
    from collections import Counter

    import pyarrow.parquet as pq

    counts = Counter()
    fields = [
        "plate",
        "drug",
        "concentration",
        "concentration_unit",
        "n_cells_trt",
        "n_cells_ctrl",
        "Cell_Name_Vevo",
        "Cell_ID_DepMap",
        "Cell_ID_Cellosaur",
    ]
    for name, path in data.items():
        if not name.startswith("train-"):
            continue
        p = pq.ParquetFile(path)
        cols = [p.schema.names.index(c) for c in fields]
        for i in range(p.num_row_groups):
            g = p.metadata.row_group(i)
            stats = [g.column(j).statistics for j in cols]
            if all(s and s.min == s.max and s.null_count == 0 for s in stats):
                counts[tuple(s.min for s in stats)] += g.num_rows
            else:
                mixed = p.read_row_group(i, columns=fields)
                counts.update(zip(*(mixed[k].to_pylist() for k in fields), strict=True))
    output = []
    for (plate, drug, dose, unit, n, m, line, dep, cell), genes in counts.items():
        if line != "A549":
            assert dep != "ACH-000681" and cell != "CVCL_0023"
            continue
        assert dep == "ACH-000681" and cell == "CVCL_0023"
        assert genes == 62710 and unit == "uM" and abs(dose - round(dose, 2)) < 1e-8
        output.append([int(plate), drug.strip(), round(dose, 2), n, m, genes])
    a = pd.DataFrame(output, columns=[*DOSES, "treated", "control", "genes"])
    assert len(a) == 1306 and not a.duplicated(list(DOSES)).any()
    assert a.groupby("plate").control.nunique().eq(1).all()
    labels = pd.read_parquet(data["sample_metadata.parquet"])
    labels["plate"] = labels.plate.str[5:].astype(int)
    labels["drug"] = labels.drug.str.strip()
    names = []
    for text in labels.drugname_drugconc:
        ((t, d, u),) = ast.literal_eval(text)
        assert u == "uM"
        names.append((t.strip(), float(d)))
    assert [t for t, d in names] == list(labels.drug)
    labels["dose"] = [d for t, d in names]
    assert set(labels.dose) == {0, 0.05, 0.5, 5}
    use = labels[labels.dose > 0]
    assert len(use) == 1316 and use.drug.nunique() == 379
    check = use.groupby(list(DOSES)).size().reset_index(name="samples")
    summary = check.merge(
        a, how="outer", on=list(DOSES), indicator=True, validate="1:1"
    )
    assert not summary._merge.eq("right_only").any()
    gaps = summary[summary._merge.eq("left_only")]
    assert len(gaps) == 2 and set(gaps.drug) == {
        "c-Kit-IN-1",
        "Methylprednisolone succinate",
    }
    summary["eligible"] = (summary.treated.ge(100) & summary.control.ge(100)).astype(
        int
    )
    return (
        summary.drop(columns="_merge").sort_values(list(DOSES)).reset_index(drop=True)
    )


def anchor_table(path, keys):
    check_hash(path, GROWTH)
    g = read(path.resolve())
    use = g[g.key.isin(keys)].drop(columns="THP1")
    assert (
        use.identity.eq("full").all()
        and use.screen.eq("PRISM secondary").all()
        and (use.lines.ge(100) | (use.panel.isna() & use.A549.isna())).all()
    )
    return use


def candidates(panel, info, counts):
    q = counts.merge(info[info.use.eq(1)], on="drug", validate="m:1").merge(
        panel, on=["key", "name"], validate="m:1"
    )
    q["in_range"] = q.dose.le(q.free_peak_min_uM).astype(int)
    q["selected"] = 0
    q["alternate"] = np.where(q.peak_2.notna(), q.dose.le(q.peak_2).astype(int), np.nan)
    pairs = []
    for (key, drug), t in q.groupby(["key", "drug"]):
        group = t[(t.eligible == 1) & (t.in_range == 1)]
        levels = sorted(group.dose.unique(), reverse=True)
        if not levels:
            continue
        high = levels[0]
        low = next((v for v in levels if v <= 0.5 * high), None)
        if low is None:
            continue
        chosen = group[group.dose.isin([high, low])]
        a = chosen.iloc[0]
        pairs.append(
            {
                "key": key,
                "name": a["name"],
                "drug": drug,
                "identity": a.identity,
                "lab": a.result,
                "high": high,
                "low": low,
                "plates": len(chosen),
                "high_plates": int(chosen.dose.eq(high).sum()),
                "low_plates": int(chosen.dose.eq(low).sum()),
                "peak": a.free_peak_min_uM,
                "other": a.peak_2,
                "covered_again": int(high <= a.peak_2)
                if pd.notna(a.peak_2)
                else np.nan,
            }
        )
    pairs = pd.DataFrame(pairs).sort_values(
        ["key", "high", "low", "plates", "drug"],
        ascending=[True, False, False, False, True],
    )
    pairs["primary"] = (~pairs.duplicated("key")).astype(int)
    for a in pairs[pairs.primary == 1].itertuples():
        q.loc[
            (q.drug == a.drug) & q.dose.isin([a.high, a.low]) & (q.eligible == 1),
            "selected",
        ] = 1
    columns = [
        "key",
        "name",
        "drug",
        "plate",
        "dose",
        "identity",
        "treated",
        "control",
        "samples",
        "eligible",
        "result",
        "free_peak_min_uM",
        "free_peak_max_uM",
        "in_range",
        "alternate",
        "selected",
    ]
    return q[columns].sort_values(["key", "drug", "dose", "plate"]), pairs


def select(pairs):
    raw = read("../repurpose/rankings.csv")
    r = raw[raw.role == "listed"].copy()
    assert len(r) == 440
    y = read("../repurpose/assays.csv").set_index("key").target
    r[METHOD] = r.key.map(y)
    methods = r.columns[4:]
    assert np.isfinite(r[methods].to_numpy()).all()
    old = json.loads(PICKS.read_text())
    assert set(old) == set(methods) - {METHOD}
    options = r[r.key.isin(pairs.key)]
    assert len(options) == 30
    lists = []
    for panel, data in [("common", options), ("original", r)]:
        for method in methods:
            ranked = data.sort_values([method, "key"], ascending=[False, True]).head(10)
            if panel == "original" and method != METHOD:
                assert list(ranked.key) == old[method], method
            for i, (_, item) in enumerate(ranked.iterrows(), 1):
                lists.append(
                    {
                        "pool": panel,
                        "method": method,
                        "rank": i,
                        "key": item.key,
                        "name": item["name"],
                        "family": item.family,
                        "prediction": item[method],
                        "pair": int(item.key in set(options.key)),
                    }
                )
    return pd.DataFrame(lists)


def run(data, growth, check, download=False):
    verify()
    if data:
        fileset = files(data, download)
        info, panel = products(fileset)
        counts = manifest(fileset)
        entries, pairs = candidates(panel, info, counts)
        write(info, "materials.csv", check)
        write(counts, "samples.csv", check)
        write(entries, "eligible.csv", check)
        write(pairs, "pairs.csv", check)
        if growth:
            write(anchor_table(growth, entries.key.unique()), "growth.csv", check)
    elif not check:
        raise ValueError("Full archive required to regenerate inputs")
    pairs = read("pairs.csv")
    lists = select(pairs)
    write(lists, "picks.csv", check)
    primary = pairs[pairs.primary == 1]
    print(
        "Eligible pairs",
        len(primary),
        "open",
        len(primary[primary.lab == "Too little data"]),
        "ranked",
        lists[lists.pool == "common"].key.nunique(),
        "picked across both pools",
        lists.key.nunique(),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path)
    p.add_argument("--growth", type=Path)
    p.add_argument("--download", action="store_true")
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    run(a.data, a.growth, a.check, a.download)

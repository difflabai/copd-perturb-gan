"""Map the three treatment registries to JUMP. Never read a disease response."""

import argparse
import gzip
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem

HERE = Path(__file__).resolve().parent
DMSO = "JCP2022_033924"
HASHES = {
    "compound.parquet": "1dd9b76ce9635cc98ea2c6a58f4c1d6ed6aafc1a3990ddcb997162d16582c00f",
    "compound.csv.gz": "8885960e92ebd99eb33699a79129f517e668d78dd94f0d7478d39c9825bd3c0a",
    "perturbation_control.csv": "f513c4017555efa486d07c3e9924944d5b0c44d2f2e76ca6e1fc934f5f718ef6",
}


def verify(folder, name):
    with (folder / name).open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == HASHES[name]


def sources(bone, brain):
    lung = HERE.parent
    bone = bone / "research/treatment"
    brain = brain / "research/treatment"
    area = {"copd": HERE, "osteo": bone / "morphology", "alz": brain / "morphology"}
    c = (
        pd.read_csv(lung / "airway/registry.csv")
        .query("status=='eligible'")
        .rename(columns={"smiles": "parent", "inchikey": "key"})
    )
    c["number"] = c.name
    z = (
        pd.read_csv(brain / "glia/registry.csv")
        .dropna(subset=["parent", "key"])
        .drop(columns=["number"])
        .rename(columns={"drug": "name", "code": "number"})
    )
    assert (z.key == z.parent.map(molecule_key).str[:14]).all()
    z["key"] = z.parent.map(molecule_key)
    b = pd.read_csv(area["osteo"] / "parents.csv", keep_default_na=False)
    for table, series in [(c, "growth"), (z, "neuron")]:
        table["series"], table["excluded"], table["in_article"] = series, "", False
    # Show coverage of function comparators in every project. They cannot enter
    # a validation ranking by this route or count as extra training samples.
    other = []
    for file in (
        lung / "hdac6/model/panel.csv",
        bone / "ffar4/model/panel.csv",
        brain / "ephx2/panel.csv",
    ):
        for r in pd.read_csv(file).drop_duplicates("name").itertuples():
            other.append((r.name, r.smiles))
    for table, names in [
        (b, ["CAY10603"]),
        (c, ["Genistein", "Apigenin"]),
        (z, ["Losmapimod", "NEFLAMAPIMOD", "Azd1981"]),
    ]:
        for r in table[table.name.isin(names)].itertuples():
            other.append((r.name, r.parent))
    other = pd.DataFrame(other, columns=["name", "parent"])
    other["key"] = other.parent.map(molecule_key)
    other = other.drop_duplicates("key")
    other["number"] = other.key.str[:14]
    other["series"], other["excluded"], other["in_article"] = "comparison", "", False
    cols = ["series", "number", "name", "key", "parent", "excluded", "in_article"]
    candidates = {}
    for task, table in [("copd", c), ("osteo", b), ("alz", z)]:
        frame = pd.concat([table[cols], other[cols]], ignore_index=True)
        good = frame.excluded.eq("")
        assert (
            frame.loc[good, "parent"].map(molecule_key) == frame.loc[good, "key"]
        ).all()
        candidates[task] = frame
    return area, candidates


def molecule_key(smiles):
    return Chem.MolToInchiKey(Chem.MolFromSmiles(smiles))


def match(table, library):
    table = table.copy()
    keys = library.Metadata_InChIKey.fillna("")
    valid = table[table.excluded.eq("")]
    conflict = valid.groupby(valid.key.str[:14]).key.nunique().gt(1).to_dict()
    same = keys.str[:14].groupby(keys.str[:14]).indices
    for i, row in valid.iterrows():
        k = row.key[:14]
        subset = library.iloc[same.get(k, [])]
        specific = subset[subset.Metadata_InChIKey == row.key]
        if len(subset) == 0:
            table.loc[i, "excluded"] = "no compound mapping"
            continue
        if len(specific) == 1:
            r = specific.iloc[0]
            reason = "exact"
        elif conflict[k]:
            table.loc[i, "excluded"] = "stereochemical conflict"
            continue
        elif len(subset) > 1:
            table.loc[i, "excluded"] = "multiple JUMP IDs"
            continue
        else:
            r = subset.iloc[0]
            if (
                r.Metadata_InChIKey[15:25] != "UHFFFAOYSA"
                and row.key[15:25] != "UHFFFAOYSA"
            ):
                table.loc[i, "excluded"] = "disagreeing defined isomers"
                continue
            reason = "connectivity"
        table.loc[i, ["jump", "image_key", "match"]] = (
            r.Metadata_JCP2022,
            r.Metadata_InChIKey,
            reason,
        )
    return table.fillna("")


def write_or_check(path, table, write):
    data = table.to_csv(index=False, float_format="%.12g")
    if path.suffix == ".gz":
        if write:
            path.write_bytes(gzip.compress(data.encode(), mtime=0))
        else:
            assert gzip.decompress(path.read_bytes()).decode() == data, path
    elif write:
        path.write_text(data)
    else:
        assert path.read_text() == data, path


def registry(folder, bone, brain):
    for file in ("compound.csv.gz", "perturbation_control.csv"):
        verify(folder, file)
    controls = pd.read_csv(folder / "perturbation_control.csv")
    assert controls.loc[
        controls.Metadata_Name == "DMSO", "Metadata_JCP2022"
    ].tolist() == [DMSO]
    library = pd.read_csv(folder / "compound.csv.gz")
    area, tables = sources(bone, brain)
    result = {name: match(table, library) for name, table in tables.items()}
    for name, table in result.items():
        print(
            name,
            pd.crosstab(
                table.series, table.match.where(table.match != "", "missing")
            ).to_dict(),
            flush=True,
        )
        assert table[table.jump != ""].groupby("jump").key.nunique().max() == 1
    return area, result


def read(folder, wanted):
    import pyarrow as pa
    import pyarrow.compute as pc
    import pyarrow.parquet as pq

    verify(folder, "compound.parquet")
    source = pq.ParquetFile(folder / "compound.parquet")
    assert source.metadata.num_rows == 803853
    names = source.schema.names
    assert names[:4] == [
        "Metadata_Source",
        "Metadata_Plate",
        "Metadata_Well",
        "Metadata_JCP2022",
    ]
    assert names[4:] == ["X_" + str(i) for i in range(1, 738)]
    interest = pa.array(sorted(wanted | {DMSO}))
    found = []
    for batch in source.iter_batches(batch_size=8192, use_threads=False):
        hits = pc.is_in(batch.column(3), value_set=interest)
        found.append(batch.filter(hits))
    data = pa.Table.from_batches(found).to_pandas(use_threads=False)
    data.columns = ["source", "plate", "well", "jump"] + names[4:]
    assert not data.duplicated(["source", "plate", "well"]).any()
    print(
        len(data),
        "wells on",
        data.groupby(["source", "plate"]).ngroups,
        "plates",
        data.jump.eq(DMSO).sum(),
        "DMSO controls",
        flush=True,
    )
    return data, names[4:]


def transform(data, columns):
    keys = ["source", "plate"]
    good = data.loc[np.isfinite(data[columns]).all(axis=1)]
    dmso = good[good.jump.eq(DMSO)].groupby(keys)
    controls = dmso[columns].mean()
    counts = dmso.size()
    query = good[good.jump.ne(DMSO)]
    pairs = pd.MultiIndex.from_frame(query[keys])
    means = controls.reindex(pairs).to_numpy(float)
    change = query[columns].to_numpy(float) - means
    use = np.isfinite(change).all(axis=1)
    selected = query.loc[use, keys + ["well", "jump"]].reset_index(drop=True)
    selected["controls"] = counts.reindex(pairs).to_numpy()[use].astype(int)
    change = change[use]
    info = []
    vectors = {}
    for jump, g in selected.groupby("jump"):
        x = change[g.index]
        n = len(x)
        if n < 2:
            continue
        lengths = np.linalg.norm(x, axis=1, keepdims=True)
        u = np.divide(x, lengths, out=np.zeros_like(x), where=lengths > 0)
        # Mean of all distinct within-compound pairs, without a dense n by n array.
        agreement = (np.sum(u.sum(axis=0) ** 2) - np.sum(u**2)) / (n * (n - 1))
        vectors[jump] = x.mean(axis=0)
        info.append(
            (
                jump,
                n,
                g.groupby(keys).ngroups,
                g.source.nunique(),
                g.controls.min(),
                float(agreement),
                np.linalg.norm(vectors[jump]),
            )
        )
    stats = pd.DataFrame(
        info,
        columns=["jump", "wells", "plates", "sources", "min_dmso", "cosine", "length"],
    )
    profiles = (
        pd.DataFrame.from_dict(vectors, orient="index", columns=columns)
        .rename_axis("jump")
        .reset_index()
    )
    return stats, profiles, selected


def run(folder, bone, brain, write):
    area, registries = registry(folder, bone, brain)
    wanted = set().union(*(set(rows.jump) for rows in registries.values())) - {""}
    data, columns = read(folder, wanted)
    stats, profiles, wells = transform(data, columns)
    centers = [f"source_{i}" for i in [2, 3, 5, 6, 8, 10, 11]]
    _, seven, _ = transform(data.loc[data.source.isin(centers)], columns)
    print(len(stats), "profiled /", len(wanted), "queried", flush=True)
    for disease, registry_ in registries.items():
        out = area[disease]
        r = registry_.merge(stats, how="left", on="jump", validate="many_to_one")
        r.loc[(r.excluded == "") & r.wells.isna(), "excluded"] = (
            "fewer than two usable wells"
        )
        ok = r.excluded.eq("")
        keep = set(r[ok].jump)
        rv = profiles[profiles.jump.isin(keep)]
        rw = wells[wells.jump.isin(keep)].sort_values(
            ["jump", "source", "plate", "well"]
        )
        assert len(rv) == len(keep)
        print(
            disease,
            r[ok].groupby("series").size().to_dict(),
            r[ok].wells.describe().to_dict(),
        )
        write_or_check(out / "coverage.csv", r, write)
        write_or_check(out / "vectors.csv.gz", rv, write)
        write_or_check(out / "wells.csv.gz", rw, write)
        write_or_check(out / "seven.csv.gz", seven[seven.jump.isin(keep)], write)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("bone", type=Path)
    p.add_argument("brain", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    run(args.folder, args.bone, args.brain, args.write)

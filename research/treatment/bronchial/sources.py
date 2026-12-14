"""Read the two bronchial biopsy studies. Only aggregate quantities are exported."""

import csv
import gzip
import hashlib
import re
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
NAMES = {
    "GSE36221_series_matrix.txt.gz": "ecad81707afde0c30e6ef30d21faea90deee1d8ae83f0cb6f5de4c76514d8f2d",
    "GSE83233_series_matrix.txt.gz": "020dd3225e0a73d7514e0720483942406234035cc74169963fa29ef774b01bf1",
    "GPL6244.annot.gz": "99ee70f87e02c75ff1c8dc57b6c40c0482c7ef2760e004301315ac34344ac6dc",
    "hbe5.xlsx": "4b1d6108db0991e6a9b1262e5d1289121f8ccc971a47868d04ebd14f1db6cc16",
    "hbe9.xlsx": "d3aad11b1717083ad5d0b33329eb0627323e13f79e130753ff95fb31b9e7f6b1",
    "GSE83233_family.soft.gz": "30826af93247b003d4726c026844e26d5d9993a50668034c10bac33eece6cc3d",
}


def checked(folder, name):
    path = folder / name
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != NAMES[name]:
            raise ValueError(f"Source mismatch in {name}")
    return path


def anno(folder, acute):
    name = "GSE83233_family.soft.gz" if acute else "GPL6244.annot.gz"
    result = {}
    with gzip.open(checked(folder, name), "rt", encoding="latin1") as stream:
        it = iter(stream)
        for line in it:
            if line.startswith("!platform_table_begin"):
                break
        header = next(it).strip().lower().split("\t")
        assert header[0] == "id"
        pos = header.index("gene symbol")
        for line in it:
            if line.startswith("!platform_table_end"):
                break
            values = line.rstrip("\n").split("\t")
            gene = values[pos].strip().upper()
            if re.fullmatch(r"[A-Z0-9][A-Z0-9_.-]*", gene) and gene != "NA":
                assert values[0] not in result
                result[values[0]] = gene
        else:
            raise ValueError("Incomplete platform table")
    return result


def study(folder, acute):
    stem = "GSE83233" if acute else "GSE36221"
    source = checked(folder, stem + "_series_matrix.txt.gz")
    fields = []
    with gzip.open(source, "rt", encoding="utf-8") as stream:
        for line in stream:
            if line.startswith("!series_matrix_table_begin"):
                break
            if not line.startswith("!Sample_"):
                continue
            key, *row = next(csv.reader([line], delimiter="\t"))
            if key == "!Sample_title":
                titles = row
            if key == "!Sample_geo_accession":
                accessions = row
            if key == "!Sample_characteristics_ch1":
                fields.append([v.rsplit(": ", 1)[-1] for v in row])
        table = pd.read_csv(stream, sep="\t", index_col=0, comment="!")
    assert list(table.columns) == accessions and len(table.columns) == len(
        set(accessions)
    )
    assert (
        np.isfinite(table.values).all()
        and table.index.is_unique
        and table.max().max() < 30
    )
    data = pd.DataFrame(np.asarray(fields).T, index=accessions)
    if acute:
        assert len(data) == 22
        data.columns = ["tissue", "treatment"]
        data["id"] = [
            int(re.fullmatch(r"Participant (\d+), .+", v).group(1)) for v in titles
        ]
        assert data.groupby("id").treatment.nunique().eq(2).all()
    else:
        assert len(data) == 221
        data.columns = ["month", "id", "age", "arm", "male"]
        data = data.astype(int)
        assert set(data.month) == {0, 6, 30} and set(data.arm) == {0, 1, 2, 3}
        assert data.id.nunique() == 90 and not data.duplicated(["month", "id"]).any()
        assert data.groupby("id").arm.nunique().eq(1).all()
    lookup = anno(folder, acute)
    genes = table.index.astype(str).map(lookup)
    matrix = table.groupby(genes).mean().T
    print(
        stem, len(table), "probes", len(matrix.columns), "annotated genes", flush=True
    )
    return data, matrix


def pairs(meta, expression, key, start, end, arms=None):
    use = meta.copy()
    if arms is not None:
        use = use[use.arm.isin(arms)]
    match = (
        use.reset_index(names="sample")
        .pivot(index="id", columns=key, values="sample")[[start, end]]
        .dropna()
    )
    before = match[start].tolist()
    after = match[end].tolist()
    assert len(before) > 0
    return meta.loc[before].reset_index(drop=True), (
        expression.loc[after].reset_index(drop=True)
        - expression.loc[before].reset_index(drop=True)
    )


def culture(folder):
    rows = []
    for num in (5, 9):
        data = pd.read_excel(
            checked(folder, f"hbe{num}.xlsx"),
            usecols=["Gene", "HBE (fold)", "HBE (P value)"],
        )
        data.columns = ["gene", "fold", "p"]
        keep = data.fold.ge(2) if num == 5 else data.fold.le(0.5)
        good = data[keep & data.p.le(0.05)].copy()
        assert good.fold.gt(0).all()
        good["gene"] = good.gene.str.strip().str.upper()
        good = good[good.gene.str.fullmatch(r"[A-Z0-9][A-Z0-9_.-]*", na=False)]
        rows.append(good)
    return (
        pd.concat(rows, ignore_index=True)
        .assign(value=lambda x: np.log2(x.fold))
        .groupby("gene")
        .value.mean()
    )


def comparisons(folder, study_name):
    acute = study_name == "acute"
    meta, x = study(folder, acute)
    if acute:
        s, d = pairs(meta, x, "treatment", "Placebo", "Budesonide")
        assert len(d) == 11
        s["arm"] = 1
        yield "budesonide_6h", s, d
    else:
        for month, arms, title in [
            (6, [1, 3], "fluticasone"),
            (6, [2], "combination"),
            (30, [1], "fluticasone"),
            (30, [2], "combination"),
            (30, [3], "withdrawal"),
        ]:
            s, d = pairs(meta, x, "month", 0, month, [0, *arms])
            yield f"{title}_{month}mo", s, d


def describe(key, meta):
    for k, block in meta.groupby("arm"):
        yield {
            "comparison": key,
            "arm": k,
            "pairs": len(block),
            "age_mean": block.age.mean() if "age" in block else np.nan,
            "male": block.male.sum() if "male" in block else len(block),
        }

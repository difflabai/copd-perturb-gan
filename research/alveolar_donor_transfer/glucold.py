"""Test frozen alveolar gene weights against paired randomized GLUCOLD biopsies."""

import argparse
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
SOURCES = {
    "GSE36221_series_matrix.txt.gz": (
        "series/GSE36nnn/GSE36221/matrix",
        "ecad81707afde0c30e6ef30d21faea90deee1d8ae83f0cb6f5de4c76514d8f2d",
    ),
    "GPL6244.annot.gz": (
        "platforms/GPL6nnn/GPL6244/annot",
        "99ee70f87e02c75ff1c8dc57b6c40c0482c7ef2760e004301315ac34344ac6dc",
    ),
}
COMPARISONS = [
    ("fluticasone_6m", 0, 6, (1, 3), (0,)),
    ("combination_6m", 0, 6, (2,), (0,)),
    ("continuous_fluticasone_30m", 0, 30, (1,), (0,)),
    ("combination_30m", 0, 30, (2,), (0,)),
    ("continuation_vs_withdrawal", 6, 30, (1,), (3,)),
]


def source(name, cache):
    base, sha = SOURCES[name]
    if cache:
        data = (cache / name).read_bytes()
    else:
        with urlopen(
            f"https://ftp.ncbi.nlm.nih.gov/geo/{base}/{name}", timeout=90
        ) as r:
            data = r.read()
    assert hashlib.sha256(data).hexdigest() == sha
    return io.TextIOWrapper(gzip.GzipFile(fileobj=io.BytesIO(data)), encoding="utf-8")


def read(cache, weights=None):
    if weights is None:
        weights = pd.read_csv(ROOT / "gene_directions.csv", index_col="gene")
    with source("GPL6244.annot.gz", cache) as f:
        for line in f:
            if line.startswith("!platform_table_begin"):
                break
        anno = pd.read_csv(
            f, sep="\t", comment="!", usecols=["ID", "Gene symbol"], dtype=str
        )
    anno = anno.dropna().set_index("ID")["Gene symbol"].str.strip()
    assert anno.index.is_unique
    # Require a single matching symbol. Compound annotations cannot match this set.
    anno = anno[anno.isin(weights.index)]
    meta = {}
    with source("GSE36221_series_matrix.txt.gz", cache) as f:
        for row in csv.reader(f, delimiter="\t"):
            if not row:
                continue
            if row[0] == "!series_matrix_table_begin":
                break
            if row[0] == "!Sample_geo_accession":
                meta["sample"] = row[1:]
            if row[0] == "!Sample_characteristics_ch1":
                key = row[1].split(" ", 1)[0]
                if key in ("patient", "time-point", "treatment"):
                    meta[key] = [int(x.rsplit(": ", 1)[1]) for x in row[1:]]
        mat = pd.read_csv(f, sep="\t", comment="!", index_col=0)
    info = pd.DataFrame(meta).set_index("sample")
    assert info.index.is_unique and info.treatment.between(0, 3).all()
    assert not info.duplicated(["patient", "time-point"]).any()
    assert info.groupby("patient").treatment.nunique().eq(1).all()
    assert set(info.index) == set(mat.columns) and mat.index.is_unique
    mat.index = mat.index.astype(str)
    common = anno.index.intersection(mat.index)
    expr = mat.loc[common, info.index].groupby(anno.loc[common]).mean()
    assert np.isfinite(expr.to_numpy()).all()
    raw = weights.loc[expr.index]
    norm = raw.div(np.linalg.norm(raw, axis=0))
    scores = info.join(expr.T @ norm)
    scores["primary_minus_empirical"] = scores.primary - scores.empirical
    audit = {
        "samples": len(info),
        "participants": int(info.patient.nunique()),
        "array_probes": len(mat),
        "matched_probes": len(common),
        "matched_genes": len(expr),
        "weight_genes": len(weights),
        "fraction_squared_weight_retained": (
            raw.pow(2).sum() / weights.pow(2).sum()
        ).to_dict(),
    }
    return scores, audit


def analyze(scores):
    metrics = ["primary", "empirical", "challenger", "primary_minus_empirical"]
    status = scores.groupby("patient").treatment.first()
    wide = scores.pivot(index="patient", columns="time-point", values=metrics)
    out = []
    rng = np.random.default_rng(231208)
    for name, lo, hi, active, control in COMPARISONS:
        changes = (wide.xs(hi, level=1, axis=1) - wide.xs(lo, level=1, axis=1)).dropna()
        a = changes.loc[
            changes.index.intersection(status.index[status.isin(active)]), metrics
        ].to_numpy()
        b = changes.loc[
            changes.index.intersection(status.index[status.isin(control)]), metrics
        ].to_numpy()
        effect = a.mean(axis=0) - b.mean(axis=0)
        boots = [
            x[rng.integers(len(x), size=(20000, len(x)))].mean(axis=1) for x in (a, b)
        ]
        low, high = np.quantile(boots[0] - boots[1], [0.025, 0.975], axis=0)
        leave = np.vstack(
            [
                (a.sum(axis=0) - a) / (len(a) - 1) - b.mean(axis=0),
                a.mean(axis=0) - (b.sum(axis=0) - b) / (len(b) - 1),
            ]
        )
        permutation = None
        if name == "fluticasone_6m":
            pool = np.concatenate((a[:, 0], b[:, 0]))
            # Each random permutation exchanges participants only; each paired change is intact.
            order = np.argsort(rng.random((50000, len(pool))), axis=1)
            null = pool[order[:, : len(a)]].mean(axis=1) - pool[
                order[:, len(a) :]
            ].mean(axis=1)
            permutation = (1 + int(np.count_nonzero(abs(null) >= abs(effect[0])))) / (
                len(null) + 1
            )
        for j, metric in enumerate(metrics):
            out.append(
                {
                    "comparison": name,
                    "method": metric,
                    "active_n": len(a),
                    "control_n": len(b),
                    "active_change": a[:, j].mean(),
                    "control_change": b[:, j].mean(),
                    "difference": effect[j],
                    "low95": low[j],
                    "high95": high[j],
                    "leave_one_min": leave[:, j].min(),
                    "leave_one_max": leave[:, j].max(),
                    "permutation_p": permutation if j == 0 else None,
                }
            )
    avail = scores.pivot(
        index="patient", columns="time-point", values="primary"
    ).notna()
    avail["baseline"] = avail[0]
    avail["baseline_6m"] = avail[0] & avail[6]
    avail["baseline_30m"] = avail[0] & avail[30]
    avail["6m_30m"] = avail[6] & avail[30]
    avail["observed_any"] = True
    return pd.DataFrame(out), avail.groupby(status).sum().reset_index()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    scores, audit = read(args.cache)
    effects, availability = analyze(scores)
    files = {
        "glucold_coverage.json": json.dumps(audit, indent=2, sort_keys=True) + "\n"
    }
    for name, df in [
        ("glucold_visits", scores.reset_index()),
        ("glucold_effects", effects),
        ("glucold_availability", availability),
    ]:
        files[name + ".csv"] = df.to_csv(index=False, float_format="%.8g")
    for name, data in files.items():
        if args.write:
            (ROOT / name).write_text(data)
        else:
            assert (ROOT / name).read_text() == data, name
    print(
        "Verified randomized GLUCOLD contrasts, available pairs and frozen expression weights."
    )

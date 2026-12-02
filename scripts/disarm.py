"""Compare frozen RNA directions to paired participants in randomized DISARM trial arms."""

import gzip
import json
import re
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from atlas import RAW
from discover import transfer
from primary import geo_header
from score import signed_prefix

OUT = Path("results/disarm")
ARMS = ("FOR/BUD", "FOR")
PRE = "pre-treatment"
POST = "post-treatment"


def cohort():
    header = geo_header(RAW / "GSE162120_series_matrix.txt.gz")
    meta = pd.DataFrame(index=next(r[1:] for r in header if r[0] == "!Sample_title"))
    for row in header:
        if row[0] == "!Sample_characteristics_ch1":
            key = row[1].split(": ", 1)[0]
            meta[key] = [s.split(": ", 1)[1] for s in row[1:]]
    assert meta.index.is_unique
    meta = meta[meta.treatment.isin(ARMS)]
    assert not meta.duplicated(["subject", "timepoint"]).any()
    assert meta.groupby("subject").treatment.nunique().eq(1).all()
    visits = meta.reset_index(names="sample").pivot(
        index="subject", columns="timepoint", values="sample"
    )
    # Record smoking status at baseline. Keep every available complete pair for the overall analysis.
    info = meta[meta.timepoint.eq(PRE)].set_index("subject")[["smoking_status"]]
    return visits.join(meta.groupby("subject").treatment.first()).join(info)


def annotation():
    mapping = {}
    with gzip.open(RAW / "gencode.v31lift37.annotation.gtf.gz", "rt") as f:
        for row in f:
            fields = row.split("\t")
            if len(fields) == 9 and fields[2] == "gene":
                attrs = dict(re.findall(r'(gene_id|gene_name) "([^"]+)"', fields[8]))
                gid, symbol = attrs["gene_id"], attrs["gene_name"]
                if gid in mapping and mapping[gid] != symbol:
                    raise ValueError(f"Inconsistent symbol for {gid}")
                mapping[gid] = symbol
    return mapping


def expression(pairs):
    cols = pairs[PRE].tolist() + pairs[POST].tolist()
    counts = pd.read_csv(
        RAW / "GSE162120_gene_NumReads.txt.gz", sep=r"\s+", index_col=0
    ).loc[:, cols]
    assert counts.index.is_unique and (counts >= 0).all().all()
    symbols = counts.index.map(annotation())
    coverage = (counts[symbols.notna()].sum() / counts.sum()).min()
    if coverage < 0.99:
        raise ValueError(f"Mapped gene identifiers cover only {coverage:.1%} of reads")
    mapped = counts.groupby(symbols).sum()
    cpm = mapped.div(mapped.sum(axis=0), axis=1) * 1e6
    usable = cpm[pairs[PRE]].ge(1).mean(axis=1).ge(0.5)
    log = np.log2(cpm.loc[usable] + 1)
    delta = log[pairs[POST]].to_numpy() - log[pairs[PRE]].to_numpy()
    return pd.DataFrame(delta, index=log.index, columns=pairs.index), {
        "source_genes": len(counts),
        "mapped_source_genes": int(symbols.notna().sum()),
        "minimum_read_coverage": float(coverage),
        "eligible_symbols": int(usable.sum()),
    }


def targets(genes):
    shifts = pd.read_csv("results/disease_signatures.csv.gz", index_col="gene")[
        ["primary"]
    ]
    shifts["GSE171541"] = transfer()["GSE171541"]
    shared = shifts.dropna().index.intersection(genes)
    direction = {name: -shifts.loc[shared, name] for name in shifts}
    predictions = defaultdict(list)
    for file in sorted(Path("results/discovery/cellgemma").glob("*.json")):
        batch = json.loads(file.read_text())
        for row in batch["predictions"]:
            prefix = signed_prefix(row["text"], row["ended"])
            assert len(prefix) == 32
            predictions[row["drug"]].append(prefix)
    assert len(predictions) == 6 and all(len(v) == 6 for v in predictions.values())
    for drug, prefixes in predictions.items():
        mean = pd.concat(prefixes, axis=1).fillna(0).mean(axis=1)
        direction["model_" + drug] = mean.loc[mean.index.intersection(genes)]
    if "FKBP5" in genes:
        direction["FKBP5"] = pd.Series([1.0], index=["FKBP5"])
    vectors = pd.DataFrame(direction).reindex(genes).fillna(0)
    return vectors.div(np.linalg.norm(vectors, axis=0), axis=1)


def summarize(deltas, metrics):
    rng = np.random.default_rng(83233)
    rows = []
    for name, frame in [("all", deltas), *deltas.groupby("smoking_status")]:
        arms = [frame.loc[frame.treatment.eq(arm), metrics].to_numpy() for arm in ARMS]
        if min(map(len, arms)) == 0:
            continue
        means = [group.mean(axis=0) for group in arms]
        # Resample whole participants, sharing draw indices across endpoints.
        boot = [
            group[rng.integers(len(group), size=(20000, len(group)))].mean(axis=1)
            for group in arms
        ]
        low, high = np.quantile(boot[0] - boot[1], [0.025, 0.975], axis=0)
        for i, metric in enumerate(metrics):
            rows.append(
                (
                    name,
                    metric,
                    len(arms[0]),
                    len(arms[1]),
                    means[0][i],
                    means[1][i],
                    means[0][i] - means[1][i],
                    low[i],
                    high[i],
                )
            )
    return pd.DataFrame(
        rows,
        columns=[
            "population",
            "endpoint",
            "n_budesonide",
            "n_control",
            "change_budesonide",
            "change_control",
            "difference",
            "low95",
            "high95",
        ],
    )


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    patients = cohort()
    patients.to_csv(OUT / "availability.csv")
    pairs = patients.dropna(subset=[PRE, POST])
    delta, audit = expression(pairs)
    weights = targets(delta.index)
    scores = pairs[["treatment", "smoking_status"]].join(delta.T @ weights)
    scores.to_csv(OUT / "participant_changes.csv")
    stats = summarize(scores, weights.columns)
    stats.to_csv(OUT / "effects.csv", index=False)
    audit["nonzero_genes_per_endpoint"] = weights.ne(0).sum().to_dict()
    audit["pass_both_reversal_intervals"] = bool(
        stats.query('population=="all" and endpoint in ["primary", "GSE171541"]')
        .low95.gt(0)
        .all()
    )
    (OUT / "audit.json").write_text(json.dumps(audit, indent=2) + "\n")
    print(stats.query('population=="all"').round(3).to_string(index=False))
    print(audit)


if __name__ == "__main__":
    main()

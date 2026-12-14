"""Freeze within-assay predictions before inspecting the cellular response."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from chemistry import HERE, exact, identity, named, output, process
from download import BASE, client
from predict import SEED, fit_predict, matrices

OMIT = ["cell-based format", "organism-based format", "subcellular format"]
RANKS = [
    "measured",
    "trees_potency",
    "ridge_potency",
    "neighbor_potency",
    "nearest_active",
    "neighbors",
    "ridge",
    "trees",
]


def cellular(folder, unmask=False):
    f = folder / "hdac" / "ec50.json"
    if not f.exists():
        r = client().get(
            BASE + "activity.json",
            params={
                "target_chembl_id": "CHEMBL1865",
                "standard_type": "EC50",
                "order_by": "activity_id",
                "limit": 1000,
            },
            timeout=60,
        )
        r.raise_for_status()
        f.write_text(r.text)
    a = json.loads(f.read_bytes())
    assert a["page_meta"]["total_count"] == len(a["activities"]) == 99
    rows = []
    for record in a["activities"]:
        desc = record["assay_description"]
        if not ("tubulin" in desc.lower() and ("A549" in desc or "BEAS-2B" in desc)):
            continue
        if (
            record["standard_units"] != "nM"
            or record["standard_relation"] != "="
            or record["standard_value"] is None
        ):
            continue
        if (
            record["assay_variant_accession"]
            or record["potential_duplicate"]
            or record["data_validity_comment"]
        ):
            continue
        key, smi = identity(record["canonical_smiles"])
        assert key and "human" in desc
        r = {
            "assay": record["assay_chembl_id"],
            "key": key,
            "smiles": smi,
            "paper": record["document_chembl_id"],
            "cell": "A549" if "A549" in desc else "BEAS-2B",
            "molecule": record["molecule_chembl_id"],
        }
        if unmask:
            r["log_cell"] = np.log10(float(record["standard_value"]))
        rows.append(r)
    assert len(rows) == 56
    digest = hashlib.sha256(
        json.dumps(a["activities"], sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    return pd.DataFrame(rows), digest


def eligible(cell, df, panel):
    seen = set((HERE / "seen.txt").read_text().split())
    denied = (
        set(panel.key)
        | set(df.loc[df.molecule.isin(seen), "key"])
        | set(cell.loc[cell.molecule.isin(seen), "key"])
    )
    clean = df.loc[~df.format.isin(OMIT) & df.relation.eq("=")].copy()
    a = clean.loc[clean.isoform == 6].copy()
    potency = np.log10(a.nm).groupby([a.key, a.paper]).median()
    repeated = set(cell.groupby("key").assay.nunique().loc[lambda z: z > 1].index)
    table = cell.sort_values("smiles").drop_duplicates(["assay", "key"]).copy()
    table["seen"] = table.key.isin(denied)
    table["multiple_assays"] = table.key.isin(repeated)
    table = table.join(potency.rename("log_enzyme"), on=["key", "paper"])
    table["eligible"] = ~table.seen & table.log_enzyme.notna()
    counts = (
        table.groupby(["cell", "paper", "assay"])
        .agg(
            parents=("key", "size"),
            prior=("seen", "sum"),
            several_assays=("multiple_assays", "sum"),
            with_enzyme=("log_enzyme", "count"),
            eligible=("eligible", "sum"),
        )
        .reset_index()
    )
    counts["records"] = counts.assay.map(cell.assay.value_counts())
    test = (
        table.loc[table.eligible].sort_values(["assay", "key"]).reset_index(drop=True)
    )
    # Compare each series independently. There is no pooled between-assay performance.
    assert len(test)
    train = clean.loc[
        ~clean.key.isin(set(cell.key) | denied) & ~clean.paper.isin(cell.paper)
    ]
    fit = (
        exact(train)
        .groupby("key")
        .median()
        .join(train.groupby("key").smiles.min())
        .reset_index()
    )
    assert set(fit.key).isdisjoint(test.key)
    assert set(train.paper).isdisjoint(cell.paper)
    return fit, test, counts


def score(pred, table):
    x = table[
        ["cell", "assay", "key", "molecule", "multiple_assays", "log_enzyme"]
    ].copy()
    assert np.array_equal(pred.key.to_numpy(), x.key.to_numpy())
    x["measured"] = -x.pop("log_enzyme")
    for k, name in zip(["trees", "ridge", "neighbors"], RANKS[1:4], strict=True):
        x[name] = -pred[k + "_six"].values
    for k in RANKS[4:]:
        x[k] = pred[k].values
    return x


def choose(table):
    top = []
    for _, sub in table.groupby("assay"):
        if len(sub) < 5:
            continue
        for rule in RANKS:
            order = sub.sort_values([rule, "key"], ascending=[False, True]).iloc[:5]
            top.append(
                order[["cell", "assay", "key", "molecule"]].assign(
                    rule=rule, slot=range(1, 6)
                )
            )
    return pd.concat(top, ignore_index=True)


def forecasts(train, test, write):
    joined = pd.concat([train, test[["key", "smiles"]]], ignore_index=True)
    y = joined[["six", "one"]].to_numpy()
    key = joined.key.to_numpy()
    x, sim = matrices(joined)
    idx = np.arange(len(train))
    hold = np.arange(len(train), len(joined))

    def fit(sub):
        h = fit_predict(key, x, sim, y, sub, hold)
        return score(h, test)

    full = fit(idx)
    output(full, "cell_scores", write)
    output(choose(pd.read_csv(HERE / "cell_scores.csv")), "cell_picks", write)
    print("Full data", len(idx), "training", len(hold), "held", flush=True)
    gen = np.random.default_rng(SEED)
    rows = []
    for i in range(1, 6):
        perm = gen.permutation(idx)
        for pct in [25, 50, 75]:
            part = perm[: round(len(perm) * pct / 100)]
            rows.append(fit(part).assign(n=len(part), rep=i, pct=pct))
        print("Subsets", i, flush=True)
    output(
        pd.concat(rows + [full.assign(n=len(idx), rep=0, pct=100)]),
        "cell_curve_scores",
        write,
    )


def main(folder, write):
    panel = named(folder)
    df, digest, _ = process(folder, panel, True)
    output(digest, "sources", False)
    cell, sig = cellular(folder)
    train, test, counts = eligible(cell, df, panel)
    output(counts.assign(matrix_sha256=sig), "cell_coverage", write)
    print(counts.to_string(index=False), flush=True)
    forecasts(train, test, write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    main(args.folder, args.write)

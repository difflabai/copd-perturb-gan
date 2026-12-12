"""Exploratory checks after seeing the lead series. Keep every original score fixed."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from assessment import bootstrap, metrics
from chemistry import HERE, exact, named, output, process, split
from download import BASE, client
from lung import OMIT
from predict import success
from unmask import ALL, details


def descriptions(folder):
    # Only descriptions, no additional response labels.
    s = client()
    look = {}
    for k, target in [(6, "CHEMBL1865"), (1, "CHEMBL325")]:
        start = 0
        while True:
            f = folder / "hdac" / f"assay{k}_{start:06d}.json"
            if not f.exists():
                r = s.get(
                    BASE + "assay.json",
                    params={
                        "target_chembl_id": target,
                        "only": "assay_chembl_id,bao_label,description,assay_cell_type,assay_type,document_chembl_id,confidence_score,assay_organism",
                        "order_by": "assay_chembl_id",
                        "limit": 1000,
                        "offset": start,
                    },
                    timeout=75,
                )
                r.raise_for_status()
                f.write_text(r.text)
            data = json.loads(f.read_bytes())
            for row in data["assays"]:
                look[row["assay_chembl_id"]] = row["description"]
            start += len(data["assays"])
            if start >= data["page_meta"]["total_count"]:
                break
    return look


def main(folder, write):
    panel = named(folder)
    df, digest, previous = process(folder, panel, True, ALL)
    output(digest, "all_sources", False)
    _, test = split(df, previous, panel)
    results = []
    forecast = pd.read_csv(HERE / "predictions.csv").query('phase=="later"')
    all_keys = set(test.key)
    full = df.loc[df.key.isin(all_keys)]
    lead = "CHEMBL5523684"
    seen = full.loc[full.paper.eq(lead), "key"]
    groups = {
        "original": full,
        "omit_paper": full[~full.key.isin(seen)],
        "omit_cluster": full[
            ~full.key.isin(forecast.loc[forecast.cluster == 26, "key"])
        ],
        "protein_or_unspecified": full[~full.format.isin(OMIT)],
        "single_protein_tag": full[full.format == "single protein format"],
        "same_molecule_id": full.merge(
            forecast[["key", "molecule"]], how="inner", validate="m:1"
        ),
    }
    for key, rows in groups.items():
        values, _ = details(rows)
        a = forecast.merge(
            values.loc[values.confirm.notna()].reset_index(), on="key", validate="1:1"
        )
        a.confirm = a.confirm.astype(int)
        comparison = metrics(a, key)
        results.append(comparison.reset_index())
        if key == "original":
            draws = bootstrap(a)
            delta = draws[:, 3] - draws[:, 1]
            print(
                "Exploratory tree vs neighbor AP interval",
                np.quantile(delta, [0.025, 0.975]),
            )
            output(
                pd.DataFrame(
                    [
                        {
                            "tree_minus_neighbor_ap": comparison.loc["trees", "ap"]
                            - comparison.loc["neighbors", "ap"],
                            "lo": np.quantile(delta, 0.025),
                            "hi": np.quantile(delta, 0.975),
                        }
                    ]
                ),
                "tree_gap",
                write,
            )
    output(pd.concat(results), "sensitivity", write)
    top = forecast.sort_values(["trees", "key"], ascending=[False, True]).head(5)
    desc = descriptions(folder)
    pick = test.loc[test.key.isin(top.key) & test.relation.eq("=")].copy()
    pick["described_recombinant"] = pick.assay.map(
        lambda x: "recombinant" in desc[x].lower()
    )
    assert set(pick.paper) == {lead} and pick.described_recombinant.all()
    output(
        pick[
            [
                "molecule",
                "key",
                "paper",
                "assay",
                "isoform",
                "format",
                "described_recombinant",
                "nm",
            ]
        ].sort_values(["key", "isoform", "assay"]),
        "tree_assays",
        write,
    )
    drug = df.loc[df.key.isin(panel.key)].merge(panel[["key", "name"]], on="key")
    id_values = exact(drug.assign(key=drug.molecule)).groupby("key").median()
    id_values["passes"] = success(id_values.to_numpy())
    id_values = (
        id_values.rename_axis("molecule")
        .reset_index()
        .merge(
            drug[["molecule", "name", "key"]].drop_duplicates(),
            on="molecule",
            validate="1:1",
        )
    )
    output(id_values, "named_ids", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    main(args.folder, args.write)

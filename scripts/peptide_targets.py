"""Check human primary targets of screened peptides against measured COPD AT2 pseudobulks."""

import re
from pathlib import Path

import numpy as np
import pandas as pd
from atlas import RAW
from discover import transfer_expression
from score import read_norm

OUT = Path("results/expanded")


def main():
    panel = pd.read_csv("data/expanded_compounds.csv").query("peptide")
    ligands = pd.read_csv(RAW / "gtop_ligands.csv", skiprows=1, dtype=str)
    primary = pd.read_csv(RAW / "gtop_primary_interactions.csv", skiprows=1, dtype=str)
    details = pd.read_csv(
        RAW / "gtop_approved_drug_detailed_interactions.csv", skiprows=1, dtype=str
    )
    keys = ["Ligand ID", "Target ID", "Target Species"]
    primary = primary[primary["Target Species"] == "Human"].merge(
        details[keys + ["Target Gene Name"]].drop_duplicates(), on=keys, how="left"
    )
    former = read_norm("primary").loc[
        :, pd.read_csv("results/cohort.csv").query('included and group == "COPD"').donor
    ]
    atlas = read_norm("atlas").loc[
        :,
        pd.read_csv("results/atlas_donors.csv")
        .query('disease=="pulmonary emphysema"')
        .donor,
    ]
    smoke, meta = transfer_expression()
    series = {
        "GSE173896": former,
        "atlas": atlas,
        "GSE171541": smoke.loc[:, meta.loc[meta.copd, "donor"]],
    }
    rows = []
    for compound in panel.itertuples():
        match = ligands[ligands["PubChem CID"].eq(str(compound.cid))]
        how = "PubChem CID"
        if match.empty:
            base = re.sub(" (acetate|hydrochloride)$", "", compound.drug)
            match = ligands[ligands.Name.str.casefold().eq(base)]
            how = (
                "ingredient name"
                if base == compound.drug
                else "parent name after salt removal"
            )
        ids = match["Ligand ID"].unique()
        targets = primary[primary["Ligand ID"].isin(ids)][
            ["Target ID", "Target", "Target Gene Name"]
        ].drop_duplicates()
        evidence = "primary"
        if targets.empty:
            evidence = "reported interaction; no human primary target assigned"
            targets = details[
                details["Ligand ID"].isin(ids) & details["Target Species"].eq("Human")
            ][["Target ID", "Target", "Target Gene Name"]].drop_duplicates()
        if targets.empty:
            rows.append(
                {
                    "drug": compound.drug,
                    "match": how if len(ids) else "unmapped",
                    "ligand_id": "|".join(ids),
                    "status": "no mapped human interaction",
                }
            )
        for target_id, target, symbol in targets.itertuples(index=False, name=None):
            for cohort, matrix in series.items():
                gene_in_data = isinstance(symbol, str) and symbol in matrix.index
                vals = matrix.loc[symbol] if gene_in_data else None
                rows.append(
                    {
                        "drug": compound.drug,
                        "match": how,
                        "ligand_id": "|".join(ids),
                        "evidence": evidence,
                        "target_id": target_id,
                        "target": target,
                        "gene": symbol,
                        "cohort": cohort,
                        "donors": matrix.shape[1],
                        "status": "measured"
                        if gene_in_data
                        else "no mapped gene in matrix",
                        "any_counts": int((vals > 0).sum()) if gene_in_data else None,
                        "at_least_one_cp10k": int((vals >= np.log(2)).sum())
                        if gene_in_data
                        else None,
                        "median_cp10k": float(np.median(np.expm1(vals)))
                        if gene_in_data
                        else None,
                    }
                )
    out = pd.DataFrame(rows)
    assert set(out.drug) == set(panel.drug)
    out.to_csv(OUT / "peptide_targets.csv", index=False)
    print(
        out.query('status=="measured" and evidence=="primary"').drug.nunique(),
        "of",
        len(panel),
        "peptides had an annotated human primary target gene on a measured panel",
    )
    print(
        out.loc[
            out.drug.isin(["liraglutide", "semaglutide", "tirzepatide"]),
            ["drug", "gene", "cohort", "any_counts", "at_least_one_cp10k", "donors"],
        ].to_string(index=False)
    )


if __name__ == "__main__":
    main()

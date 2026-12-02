"""Score CellGemma signed residual prefixes against measured donor-level RNA contrasts."""

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
from atlas import PROCESSED
from compounds import PANEL

OUT = Path("results")


def read_norm(prefix):
    return pd.read_csv(
        PROCESSED / f"{prefix}_logcp10k.tsv.gz", sep="\t", index_col="gene"
    )


def contrast(matrix, case, control):
    if min(len(case), len(control)) < 1 or not set(case).isdisjoint(control):
        raise ValueError("Need two nonempty disjoint groups")
    return matrix.loc[:, case].mean(axis=1) - matrix.loc[:, control].mean(axis=1)


def signatures():
    primary = read_norm("primary")
    meta = (
        pd.read_csv(OUT / "cohort.csv", index_col="donor")
        .query("included")
        .loc[primary.columns]
    )
    primary = primary.loc[(primary >= np.log(2)).sum(axis=1) >= 3]
    case = meta.index[meta.group == "COPD"]
    control = meta.index[meta.group == "smoking control"]
    atlas = read_norm("atlas")
    other = pd.read_csv(OUT / "atlas_donors.csv", index_col="donor")
    common = primary.index.intersection(atlas.index)
    primary = primary.loc[common]
    shifts = {
        "primary": contrast(primary, case, control),
        "atlas": contrast(
            atlas,
            other.index[other.disease == "pulmonary emphysema"],
            other.index[other.disease == "normal"],
        ).reindex(common),
    }
    for wave, group in meta.groupby("sample_wave"):
        shifts[wave] = contrast(
            primary, case.intersection(group.index), control.intersection(group.index)
        )
    shifts["wave_balanced"] = (shifts["original"] + shifts["added"]) / 2
    # Exploratory age/sex adjustment with few control donors. Keep the original decision fixed.
    design = np.column_stack(
        [
            np.ones(len(meta)),
            meta.group.eq("COPD"),
            meta.development_stage.str.extract(r"^(\d+)")[0].astype(float),
            meta.sex.eq("male"),
            meta.sample_wave.eq("added"),
        ]
    ).astype(float)
    assert np.linalg.matrix_rank(design) == design.shape[1]
    shifts["covariate_sensitivity"] = pd.Series(
        np.linalg.lstsq(design, primary.T.values, rcond=None)[0][1], index=common
    )
    for d in meta.index:
        shifts["omit_" + d] = contrast(
            primary, case.difference([d]), control.difference([d])
        )
    adams = read_norm("adams")
    a = pd.read_csv(OUT / "adams_donors.csv", index_col="donor").query("included")
    shifts["adams"] = contrast(
        adams, a.index[a.group == "COPD"], a.index[a.group == "Control"]
    ).reindex(common)
    shifts["bulk_adjusted"] = (
        pd.read_csv(PROCESSED / "bulk_signature.csv", index_col="gene")
        .iloc[:, 0]
        .reindex(common)
    )
    table = pd.DataFrame(shifts)
    if not np.isfinite(table.drop(columns=["adams", "bulk_adjusted"])).all().all():
        raise ValueError("Non-finite disease contrast")
    return table


def signed_prefix(text, ended, limit=32):
    words = text.split()
    if not ended and text and not text[-1].isspace():
        words = words[:-1]
    genes = {}
    for word in words:
        match = re.fullmatch(r"([+-])([A-Za-z0-9][A-Za-z0-9.\-]*)", word)
        if match:
            name = match[2].upper()
            genes.setdefault(name, 1 if match[1] == "+" else -1)
        if len(genes) == limit:
            break
    return pd.Series(genes, dtype=float)


def reversal(shift, prefix):
    shift = shift.dropna()
    use = prefix.index.intersection(shift.index)
    norm = np.linalg.norm(shift.values) * np.linalg.norm(prefix.loc[use].values)
    return -float(shift.loc[use] @ prefix.loc[use]) / norm if norm else 0.0, len(use)


def main():
    disease = signatures()
    disease.to_csv(OUT / "disease_signatures.csv.gz", index_label="gene")
    compare = pd.DataFrame(
        {
            "genes": disease.count(),
            "spearman_vs_primary": disease.corr(method="spearman")["primary"],
        }
    )
    compare.to_csv(OUT / "signature_agreement.csv", index_label="contrast")
    rows = []
    for file in sorted((OUT / "cellgemma").glob("*.json")):
        batch = json.loads(file.read_text())
        cfg = batch["config"]
        for pred in batch["predictions"]:
            prefix = signed_prefix(pred["text"], pred["ended"])
            if len(prefix) != 32:
                raise ValueError(f"Incomplete generated gene prefix in {file}")
            row = {"donor": cfg["donor"], "seed": cfg["seed"], "drug": pred["drug"]}
            for name, shift in disease.items():
                score, overlap = reversal(shift, prefix)
                row[name] = score
                if name == "primary":
                    row["overlap_of_32"] = overlap
            rows.append(row)
    scores = pd.DataFrame(rows).set_index(["drug", "donor", "seed"]).sort_index()
    expected = pd.MultiIndex.from_product(
        [PANEL, ["Emp1", "Emp2", "Emp3"], [17, 43]], names=scores.index.names
    )
    if scores.index.has_duplicates or set(scores.index) != set(expected):
        raise ValueError("Incomplete or duplicate screen")
    scores.to_csv(OUT / "drug_scores.csv")
    main_columns = [
        "primary",
        "atlas",
        "adams",
        "bulk_adjusted",
        "original",
        "added",
        "wave_balanced",
        "covariate_sensitivity",
    ]
    rank = scores.groupby("drug")[main_columns].mean()
    rank["min_overlap_of_32"] = scores.groupby("drug").overlap_of_32.min()
    rank["positive_donors_of_3"] = (
        scores.primary.groupby(["drug", "donor"]).mean().gt(0).groupby("drug").sum()
    )
    rank["positive_seeds_of_2"] = (
        scores.primary.groupby(["drug", "seed"]).mean().gt(0).groupby("drug").sum()
    )
    rank["positive_prompts_of_6"] = scores.primary.gt(0).groupby("drug").sum()
    leaveout = scores.filter(like="omit_").groupby("drug").mean()
    rank["min_omit_one"] = leaveout.min(axis=1)
    rank["max_omit_one"] = leaveout.max(axis=1)
    rank["passes_pilot_rule"] = (
        (rank.primary > 0)
        & (rank.positive_donors_of_3 >= 2)
        & (rank.positive_seeds_of_2 == 2)
        & (rank.atlas > 0)
    )
    rank = rank.sort_values("primary", ascending=False)
    rank.to_csv(OUT / "drug_ranking.csv")
    print(rank.round(4).to_string())


if __name__ == "__main__":
    main()

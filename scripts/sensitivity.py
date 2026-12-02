"""Post-screen checks for gene-list length and donor library normalization."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from score import contrast, read_norm, reversal, signed_prefix


def relative_log(matrix):
    # Geometric reference across donors, estimated within each cohort separately.
    counts = np.expm1(matrix)
    ref = counts.loc[(counts > 0).all(axis=1) & (counts.mean(axis=1) >= 1)]
    geometric = np.exp(np.log(ref).mean(axis=1))
    size = ref.div(geometric, axis=0).median(axis=0)
    return np.log1p(counts.div(size, axis=1))


def main():
    reference = pd.read_csv("results/disease_signatures.csv.gz", index_col="gene")
    shifts = {}
    for name, file, positive, negative in [
        ("primary", "cohort", "COPD", "smoking control"),
        ("atlas", "atlas_donors", "pulmonary emphysema", "normal"),
        ("adams", "adams_donors", "COPD", "Control"),
    ]:
        matrix = read_norm(name)
        meta = pd.read_csv(f"results/{file}.csv", index_col="donor").loc[matrix.columns]
        label = meta["disease" if name == "atlas" else "group"]
        shifts[name] = contrast(
            relative_log(matrix),
            meta.index[label == positive],
            meta.index[label == negative],
        ).reindex(reference.index)
    rows = []
    for p in sorted(Path("results/cellgemma").glob("*.json")):
        batch = json.loads(p.read_text())
        for pred in batch["predictions"]:
            for n in (16, 32, 64):
                signed = signed_prefix(pred["text"], pred["ended"], n)
                for name in ("primary", "atlas", "adams"):
                    for norm, t in [
                        ("cp10k", reference[name]),
                        ("median_ratio", shifts[name]),
                    ]:
                        value, overlap = reversal(t, signed)
                        rows.append(
                            {
                                "drug": pred["drug"],
                                "donor": batch["config"]["donor"],
                                "seed": batch["config"]["seed"],
                                "n_requested": n,
                                "n_used": len(signed),
                                "cohort": name,
                                "normalization": norm,
                                "score": value,
                                "overlap": overlap,
                            }
                        )
    scores = pd.DataFrame(rows)
    scores.to_csv("results/screen_sensitivity.csv.gz", index=False)
    result = (
        scores.groupby(["cohort", "normalization", "n_requested", "drug"])
        .score.mean()
        .rename("score")
        .reset_index()
    )
    count = (
        result.assign(positive=result.score > 0)
        .groupby(["cohort", "normalization", "n_requested"])
        .positive.sum()
    )
    count.to_csv("results/sensitivity_positive_counts.csv")
    print(count)


if __name__ == "__main__":
    main()

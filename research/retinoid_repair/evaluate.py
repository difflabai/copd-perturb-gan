"""Score frozen forecasts against held-out cell lines and the disjoint donor contrast."""

import argparse
import gzip
import json
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from signatures import DRUGS, HERE, LUNG, project, records, training

sys.path.insert(0, str(HERE.parents[1] / "scripts"))
from score import signed_prefix

SOLVENT = "dimethyl sulfoxide"


def save(frame, name, write):
    text = frame.to_csv(index=False, float_format="%.10g", lineterminator="\n")
    path = HERE / name
    if write:
        path.write_text(text)
    else:
        assert path.read_text() == text, name
    return frame


def cosine(a, b):
    """Cosine on the gene union with absent genes coded as zero."""
    norm = np.linalg.norm(a) * np.linalg.norm(b)
    shared = a.index.intersection(b.index)
    return float(a.loc[shared] @ b.loc[shared]) / norm if norm else 0.0


def prefixes(write):
    panel = [r["drug"] for r in json.loads((HERE / "panel.json").read_text())]
    donors = pd.read_csv(HERE / "donors.csv").query("role == 'prompt'").donor
    expected = {(d, s, g) for d in donors for s in (17, 43) for g in panel}
    predictions = {}
    lengths = []
    for file in sorted((HERE / "predictions").glob("*.json")):
        data = json.loads(file.read_text())
        cfg = data["config"]
        assert cfg["drugs"] == [r["drug"] for r in data["predictions"]]
        for r in data["predictions"]:
            key = cfg["donor"], cfg["seed"], r["drug"]
            prefix = signed_prefix(r["text"], r["ended"])
            assert key not in predictions
            lengths.append((*key, len(prefix), r["ended"], data["max_new_tokens"]))
            predictions[key] = prefix
    assert predictions.keys() == expected
    save(
        pd.DataFrame(
            lengths,
            columns=["donor", "seed", "drug", "signed_genes", "ended", "max_tokens"],
        ).sort_values(["donor", "seed", "drug"]),
        "prefix_lengths.csv",
        write,
    )
    return predictions


def forecasts(raw):
    units = training(raw)
    center, axes, _, _ = project(units)
    means = units.groupby(level="drug").mean().T
    vectors = {}
    for drug in DRUGS:
        full = means[drug]
        vectors[drug] = {
            "matched_mean": full,
            "pooled_mean": means.mean(axis=1),
            "projected_mean": pd.Series(
                ((full.to_numpy() - center) @ axes.T) @ axes + center, index=full.index
            ),
        }
    for variant in ("primary", "challenger"):
        for seed in (22, 251):
            with np.load(HERE / "weights" / f"{variant}-{seed}.npz") as archive:
                np.testing.assert_array_equal(archive["genes"], means.index)
                np.testing.assert_array_equal(archive["drugs"], DRUGS)
                # Each forecast must use the basis on which that fit trained.
                for step in (750, 1500, 3000):
                    decoded = (
                        archive[f"pc_{step}"] @ archive["axes"] + archive["center"]
                    )
                    for i, drug in enumerate(DRUGS):
                        vectors[drug][f"{variant}_{seed}_{step}"] = pd.Series(
                            decoded[i], index=full.index
                        )
        for d in DRUGS:
            vectors[d][variant] = (
                vectors[d][f"{variant}_22_3000"] + vectors[d][f"{variant}_251_3000"]
            ) / 2
    return vectors


def lung_scores(raw, pred, write):
    vectors = forecasts(raw)
    comparisons = [
        (method, a, b, cosine(vectors[a][method], vectors[b][method]))
        for method in (
            "primary",
            "matched_mean",
            "projected_mean",
            "primary_22_750",
            "primary_251_750",
            "primary_22_1500",
            "primary_251_1500",
            "primary_22_3000",
            "primary_251_3000",
        )
        for a, b in combinations(DRUGS, 2)
    ]
    save(
        pd.DataFrame(
            comparisons, columns=["method", "drug_a", "drug_b", "forecast_cosine"]
        ),
        "between_drugs.csv",
        write,
    )
    for drug in {k[2] for k in pred} & set(DRUGS):
        matches = [s for (_, _, g), s in pred.items() if g == drug and len(s) == 32]
        if len(matches) != 6:
            continue
        vectors[drug]["cellgemma"] = pd.concat(matches, axis=1).fillna(0).mean(axis=1)
    rows = []
    identity = []
    for key, drug, line, hours, dose, measured in records(raw, True):
        split = "lung" if line in LUNG else "breast"
        for method in ("primary", "challenger", "matched_mean", "projected_mean"):
            matched = cosine(vectors[drug][method], measured)
            alternatives = [
                cosine(vectors[d][method], measured) for d in DRUGS if d != drug
            ]
            identity.append(
                (
                    split,
                    key,
                    drug,
                    method,
                    matched,
                    np.mean(alternatives),
                    max(alternatives),
                    1 + sum(v > matched for v in alternatives),
                    sum(v == matched for v in alternatives),
                )
            )
        for method, vector in sorted(vectors[drug].items()):
            overlap = int(
                (
                    vector.loc[vector.index.intersection(measured.index)].ne(0)
                    & measured.loc[vector.index.intersection(measured.index)].ne(0)
                ).sum()
            )
            rows.append(
                (
                    split,
                    key,
                    drug,
                    line,
                    hours,
                    dose,
                    method,
                    len(measured),
                    overlap,
                    cosine(vector, measured),
                )
            )
    save(
        pd.DataFrame(
            identity,
            columns=[
                "split",
                "experiment",
                "drug",
                "method",
                "matched",
                "mean_other_label",
                "best_other_label",
                "rank",
                "other_labels_tied",
            ],
        ),
        "label_retrieval.csv",
        write,
    )
    scores = save(
        pd.DataFrame(
            rows,
            columns=[
                "split",
                "experiment",
                "drug",
                "line",
                "hours",
                "library_dose",
                "method",
                "measured_genes",
                "nonzero_overlap",
                "cosine",
            ],
        ),
        "line_scores.csv",
        write,
    )
    per_line = scores.groupby(
        ["split", "drug", "line", "method"], as_index=False
    ).cosine.mean()
    per_drug = per_line.groupby(
        ["split", "drug", "method"], as_index=False
    ).cosine.mean()
    save(per_drug, "drug_scores.csv", write)
    save(
        per_drug.groupby(["split", "method"])
        .cosine.agg(["mean", "count"])
        .reset_index()
        .rename(columns={"count": "drugs"}),
        "model_scores.csv",
        write,
    )
    return per_drug


def donor_scores(pred, write):
    with gzip.open(HERE / "reference_genes.txt.gz", "rt") as stream:
        genes = stream.read().splitlines()
    atlas = pd.read_csv(
        HERE / "capillary.csv.gz", index_col="gene", float_precision="round_trip"
    )
    atlas = atlas.loc[atlas.index.intersection(genes)]
    meta = pd.read_csv(HERE / "donors.csv").query("role == 'reserved'")
    assert not set(meta.donor) & {k[0] for k in pred}
    controls = meta[meta.group == "smoking control"].donor.tolist()
    cases = meta[meta.group == "COPD"].donor.tolist()
    assert min(len(controls), len(cases)) >= 2
    rows = []
    for omit in ["none", *sorted(meta.donor)]:
        contrast = atlas[[d for d in controls if d != omit]].mean(axis=1) - atlas[
            [d for d in cases if d != omit]
        ].mean(axis=1)
        for (donor, seed, drug), s in sorted(pred.items()):
            score = (
                cosine(s[s.index.isin(atlas.index)], contrast)
                if len(s) == 32
                else np.nan
            )
            rows.append((omit, donor, seed, drug, score))
    scores = pd.DataFrame(
        rows, columns=["omitted_donor", "prompt_donor", "seed", "drug", "cosine"]
    )
    keys = ["omitted_donor", "prompt_donor", "seed"]
    vehicle = scores.loc[scores.drug == SOLVENT, keys + ["cosine"]].rename(
        columns={"cosine": "solvent_cosine"}
    )
    scores = scores.merge(vehicle, on=keys, validate="many_to_one")
    scores["over_solvent"] = scores.cosine - scores.solvent_cosine
    return save(scores, "donor_scores.csv", write)


def decision(lines, donors, write):
    tests = lines[lines.split == "lung"].pivot(
        index="drug", columns="method", values="cosine"
    )
    full = donors[donors.omitted_donor == "none"]
    omit = (
        donors[donors.omitted_donor != "none"]
        .groupby(["drug", "omitted_donor"])
        .over_solvent.mean()
    )
    rows = []
    for drug, group in full[full.drug != SOLVENT].groupby("drug"):
        scores = tests.reindex([drug]).iloc[0]
        has = pd.notna(scores.get("primary"))
        better = has and scores.primary > max(scores.matched_mean, scores.pooled_mean)
        gemma = pd.notna(scores.get("cellgemma")) and scores.cellgemma > 0
        pos = int((group.over_solvent > 0).sum())
        loo = omit.loc[drug].min()
        rows.append(
            (
                drug,
                has,
                bool(better) if has else None,
                scores.get("cellgemma", np.nan),
                int(group.cosine.notna().sum()),
                group.cosine.mean(),
                group.over_solvent.mean(),
                pos,
                int(group.over_solvent.notna().sum()),
                len(group),
                loo,
                bool(better and gemma and pos == len(group) and loo > 0),
            )
        )
    return save(
        pd.DataFrame(
            rows,
            columns=[
                "drug",
                "matched_lung_measurement",
                "pgan_beats_both",
                "cellgemma_lung_cosine",
                "complete_drug_prefixes",
                "mean_donor_cosine",
                "mean_over_solvent",
                "donor_seeds_above_solvent",
                "complete_pairs",
                "donor_seeds",
                "min_omission_mean_over_solvent",
                "nominate",
            ],
        ),
        "decisions.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--raw", type=Path, required=True)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    preds = prefixes(args.write)
    print(
        decision(
            lung_scores(args.raw, preds, args.write),
            donor_scores(preds, args.write),
            args.write,
        ).to_string(index=False)
    )

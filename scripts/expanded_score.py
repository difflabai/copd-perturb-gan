"""Score every retained perturbation on the disease contrasts, ParticleGAN and FEV1 networks."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from atlas import PROCESSED
from bulk import read as read_bulk
from discover import EXPERIMENT, LINES, library, transfer
from expanded_generate import DONORS, ROOT
from sample import sample
from scipy import sparse
from score import reversal, signed_prefix
from train import SEEDS

PANEL = Path("data/expanded_compounds.csv")
COHORTS = ["primary", "GSE171541"]


def runs(panel, stage):
    rows, vectors = [], []
    for path in sorted((ROOT / stage).glob("*.json")):
        record = json.loads(path.read_text())
        cfg = record["config"]
        assert cfg["stage"] == stage
        for item in record["predictions"]:
            signed = signed_prefix(item["text"], item["ended"])
            assert len(signed) == 32
            rows.append((item["drug"], cfg["donor"]))
            vectors.append(signed)
    idx = pd.MultiIndex.from_tuples(rows, names=["drug", "donor"])
    expected = pd.MultiIndex.from_product([panel.index, DONORS], names=idx.names)
    if idx.has_duplicates or set(idx) != set(expected):
        raise ValueError(f"Incomplete {stage} inference: {len(idx)} of {len(expected)}")
    frame = pd.DataFrame(vectors, index=idx).fillna(0).sort_index()
    assert frame.abs().sum(axis=1).eq(32).all()
    return frame


def cosine(vectors, direction):
    norm = np.linalg.norm(vectors, axis=1) * np.linalg.norm(direction)
    return np.divide(
        vectors @ direction, norm, out=np.zeros(len(vectors)), where=norm > 0
    )


def direction_scores(vectors):
    target = pd.read_csv("results/disease_signatures.csv.gz", index_col="gene")
    target["GSE171541"] = transfer()["GSE171541"]
    common = target[COHORTS].dropna().index
    target = target.loc[common]
    result = pd.DataFrame(index=vectors.index)
    for name in COHORTS + ["atlas", "adams"]:
        shift = target[name].dropna()
        x = vectors.reindex(columns=shift.index, fill_value=0).to_numpy()
        result[name] = cosine(x, -shift.to_numpy())
        result[name + "_genes"] = np.count_nonzero(x, axis=1)
    return result, target


def gan_scores(vectors):
    root = Path("models/conditional/native_all")
    selected = json.loads(
        Path("results/conditional/native_all/selection.json").read_text()
    )["selected"]
    cells = sparse.load_npz(PROCESSED / "cells.npz")
    cells = cells.multiply(10000 / np.maximum(1, cells.sum(axis=1))).tocsr()
    cells.data = np.log1p(cells.data)
    genes = pd.Index(pd.read_csv(PROCESSED / "genes.csv").gene)
    donor = pd.read_csv(PROCESSED / "cell_donors.csv").donor_id.to_numpy()
    groups = pd.read_csv("results/cohort.csv", index_col="donor").group
    modules = []
    for fold in range(3):
        with np.load(f"models/at2/fold{fold}-projection.npz") as p:
            x = vectors.reindex(columns=p["genes"], fill_value=0).to_numpy()
            overlap = np.count_nonzero(x, axis=1)
            perturb = (x @ p["axes"].T) / p["sd"]
            idx = genes.get_indexer(p["genes"])
            assert min(idx) >= 0
            pc = ((cells[:, idx].toarray() - p["center"]) @ p["axes"].T) / p["sd"]
            donor_pcs = pd.DataFrame(
                {d: pc[donor == d].mean(axis=0) for d in p["training"]}
            ).T
            diff = donor_pcs.groupby(groups).mean()
            empirical = cosine(
                perturb, (diff.loc["smoking control"] - diff.loc["COPD"]).to_numpy()
            )
        for seed in SEEDS:
            path = root / f"outer{fold}-seed{seed}-step{selected[str(fold)]}.pt"
            control, case = [
                sample(path, seed, 2048, 3900 + seed, label).mean(axis=0)
                for label in (0, 1)
            ]
            scores = pd.DataFrame(
                {
                    "fold": fold,
                    "training_seed": seed,
                    "overlap": overlap,
                    "gan": cosine(perturb, control - case),
                    "empirical": empirical,
                },
                index=vectors.index,
            )
            modules.append(scores.reset_index())
    return pd.concat(modules, ignore_index=True)


def lung_scores(vectors):
    expr, meta = read_bulk()
    tests = pd.read_csv("results/fev1_predictions.csv").query(
        'arm=="neural_ensemble" and group=="case"'
    )
    parts = []
    for fold, test in tests.groupby("fold"):
        gsm = test.gsm.to_list()
        replay = []
        for seed in SEEDS:
            with np.load(f"models/fev1/fold{fold}-seed{seed}.npz") as m:
                x = expr.loc[m["genes"], gsm].T.to_numpy()
                pc = ((x - m["mean"]) / m["sd"] - m["pca_mean"]) @ m["axes"].T
                features = (
                    np.column_stack([meta.loc[gsm, ["age", "male", "packyears"]], pc])
                    - m["feature_mean"]
                ) / m["feature_sd"]
                h0 = features @ m["w1"] + m["b1"]
                raw = vectors.reindex(columns=m["genes"], fill_value=0).to_numpy()
                delta = (0.1 * raw @ m["axes"].T / m["feature_sd"][3:]) @ m["w1"][3:]
                baseline = np.tanh(h0) @ m["w2"] + m["b2"]
                replay.append((baseline * m["y_sd"] + m["y_mean"]).ravel())
                change = (
                    (np.tanh(h0[None] + delta[:, None]) - np.tanh(h0)[None])
                    @ m["w2"]
                    * m["y_sd"]
                )
                part = pd.DataFrame(
                    {
                        "fold": fold,
                        "training_seed": seed,
                        "cases": len(gsm),
                        "overlap": np.count_nonzero(raw, axis=1),
                        "fev1_sensitivity": change.mean(axis=(1, 2)),
                    },
                    index=vectors.index,
                )
                parts.append(part.reset_index())
        np.testing.assert_allclose(np.mean(replay, axis=0), test.prediction, atol=1e-8)
    return pd.concat(parts, ignore_index=True)


def measured(panel, target):
    up, down = library("up"), library("down")
    primary = pd.read_csv("results/disease_signatures.csv.gz", index_col="gene").primary
    eligible = set(primary.index)
    rows = []
    for term in sorted(up.keys() & down.keys()):
        line, drug, _ = EXPERIMENT.fullmatch(term).groups()
        drug = " ".join(drug.lower().split())
        if drug not in panel.index or up[term] is None or down[term] is None:
            continue
        pos = (up[term] - down[term]) & eligible
        neg = (down[term] - up[term]) & eligible
        if len(pos) + len(neg) < 10:
            continue
        signed = pd.Series(
            {**dict.fromkeys(sorted(pos), 1.0), **dict.fromkeys(sorted(neg), -1.0)}
        )
        rows.append(
            (drug, line, term, *[reversal(target[name], signed)[0] for name in COHORTS])
        )
    return pd.DataFrame(rows, columns=["drug", "line", "experiment", *COHORTS])


def summary(panel, donors, measure):
    avg = donors.groupby("drug").mean()
    result = panel[
        [
            "stratum",
            "otc",
            "peptide",
            "example_ndc",
            "example_category",
            "example_route",
            "otc_routes",
            "otc_drugsfda_exact",
        ]
    ].join(avg)
    result["worst_human"] = result[COHORTS].min(axis=1)
    for c in COHORTS:
        result[c + "_positive_donors"] = donors[c].gt(0).groupby("drug").sum()
    m = measure.groupby(["drug", "line"])[COHORTS].mean()
    for line in LINES:
        for c in COHORTS:
            result[f"measured_{line}_{c}"] = (
                m.xs(line, level="line")[c].reindex(result.index)
                if line in m.index.get_level_values("line")
                else np.nan
            )
    result["measured_lines"] = (
        result[[f"measured_{line}_primary" for line in LINES]].notna().sum(axis=1)
    )
    result["direction_gate"] = (
        (result.worst_human > 0)
        & (result.primary_positive_donors >= 2)
        & (result.GSE171541_positive_donors >= 2)
        & (result.gan > 0)
        & (result.empirical > 0)
    )
    result = result.sort_values(["worst_human", "drug"], ascending=[False, True])
    result.insert(0, "rank", np.arange(1, len(result) + 1))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--stage", choices=["screen", "repeat", "gate_repeat"], default="screen"
    )
    args = parser.parse_args()
    torch.set_num_threads(1)
    panel = pd.read_csv(PANEL, index_col="drug")
    if args.stage != "screen":
        panel = panel.loc[pd.read_csv(ROOT / f"{args.stage}_panel.csv").drug]
    vectors = runs(panel, args.stage)
    donors, target = direction_scores(vectors)
    gan = gan_scores(vectors)
    lung = lung_scores(vectors)
    measure = measured(panel, target)
    for name, df in [("gan_folds", gan), ("fev1_folds", lung)]:
        df.to_csv(
            ROOT / f"{args.stage}_{name}.csv.gz",
            index=False,
            compression={"method": "gzip", "mtime": 0},
        )
    ga = (
        gan.groupby(["drug", "donor"])[["gan", "empirical", "overlap"]]
        .mean()
        .rename(columns={"overlap": "gan_genes"})
    )
    lung["weighted"] = lung.fev1_sensitivity * lung.cases
    la = lung.groupby(["drug", "donor"]).agg(
        {"weighted": "sum", "cases": "sum", "overlap": "mean"}
    )
    la["fev1_sensitivity"] = la.weighted / la.cases
    donors = donors.join(ga).join(
        la[["fev1_sensitivity", "overlap"]].rename(columns={"overlap": "fev1_genes"})
    )
    donors.to_csv(ROOT / f"{args.stage}_donors.csv")
    result = summary(panel, donors, measure)
    result.to_csv(ROOT / f"{args.stage}_ranks.csv")
    if args.stage == "screen":
        measure.to_csv(ROOT / "measured_experiments.csv", index=False)
        candidates = []
        for _, g in result.groupby("stratum"):
            candidates.extend([(d, "top") for d in g.index[:3]])
            candidates.append((g.index[len(g) // 2], "middle"))
        references = [(result[result.otc_drugsfda_exact].index[0], "confirmed_OTC")]
        references.extend(
            (d, "reference")
            for d in (
                "budesonide",
                "hydrocortisone",
                "liraglutide",
                "semaglutide",
                "tirzepatide",
            )
        )
        for drug, reason in references:
            if drug in result.index and drug not in dict(candidates):
                candidates.append((drug, reason))
        pd.DataFrame(candidates, columns=["drug", "selection"]).to_csv(
            ROOT / "repeat_panel.csv", index=False
        )
        extra = result.index[
            result.direction_gate & ~result.index.isin(dict(candidates))
        ]
        pd.DataFrame({"drug": extra, "selection": "other_screen_gate"}).to_csv(
            ROOT / "gate_repeat_panel.csv", index=False
        )
    else:
        before = pd.read_csv(ROOT / "screen_ranks.csv", index_col="drug")
        check = (
            pd.read_csv(ROOT / f"{args.stage}_panel.csv", index_col="drug")
            .join(before.add_prefix("screen_"))
            .join(result.add_prefix("repeat_"))
        )
        cols = [f"screen_measured_{line}_{c}" for line in LINES for c in COHORTS]
        check["passes_both_model_runs"] = (
            check.screen_direction_gate & check.repeat_direction_gate
        )
        check["measured_both_lines_positive"] = check[cols].gt(0).all(axis=1)
        check["agrees_with_available_measurements"] = ~check[cols].le(0).any(axis=1)
        check["exploratory_rna_followup"] = (
            check.selection.isin(["top", "other_screen_gate"])
            & check.passes_both_model_runs
            & check.agrees_with_available_measurements
        )
        check["supported_by_both_runs_and_measured"] = (
            check.selection.isin(["top", "other_screen_gate"])
            & check.passes_both_model_runs
            & check.measured_both_lines_positive
        )
        check.to_csv(ROOT / f"{args.stage}_decisions.csv")
    print(
        f"{args.stage}: {len(result)} drugs, {len(donors)} profiles, {len(gan)} GAN and {len(lung)} lung-function network scores"
    )
    print(
        result.groupby("stratum")
        .head(3)[
            [
                "stratum",
                "rank",
                "worst_human",
                "gan",
                "empirical",
                "fev1_sensitivity",
                "measured_lines",
            ]
        ]
        .round(4)
    )


if __name__ == "__main__":
    main()

"""Replay model input hashes, coverage and the two disease-reference scores."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from cellgemma import MODEL, PREAMBLE, REV, ranked
from discover import transfer
from expanded_generate import DONORS, ROOT, batches, digest
from huggingface_hub import hf_hub_download
from score import reversal, signed_prefix


def main():
    panel = pd.read_csv("data/expanded_compounds.csv")
    assert (
        panel.inchikey.is_unique and panel.drug.is_unique and panel.smiles.notna().all()
    )
    mean = pd.Series(
        json.loads(
            Path(
                hf_hub_download(
                    MODEL, "decoders/tahoe/mean_delta_global.json", revision=REV
                )
            ).read_text()
        )
    )
    atlas = pd.read_csv(
        "data/processed/atlas_logcp10k.tsv.gz", sep="\t", index_col="gene"
    )
    atlas = atlas.loc[atlas.index.intersection(mean.index)]
    shifts = pd.read_csv("results/disease_signatures.csv.gz", index_col="gene")[
        ["primary"]
    ]
    shifts["GSE171541"] = transfer()["GSE171541"]
    shifts = shifts.dropna()
    for stage in ("screen", "repeat", "gate_repeat"):
        part = (
            panel
            if stage == "screen"
            else panel[panel.drug.isin(pd.read_csv(ROOT / f"{stage}_panel.csv").drug)]
        )
        donors = pd.read_csv(ROOT / f"{stage}_donors.csv").set_index(["drug", "donor"])
        expected = pd.MultiIndex.from_product(
            [part.drug, DONORS], names=donors.index.names
        )
        assert donors.index.is_unique and set(donors.index) == set(expected)
        seen = set()
        for donor in DONORS:
            source = ranked(atlas[donor])
            avg = ranked((atlas[donor] + mean.loc[atlas.index]).clip(lower=0))
            for batch_num, rows in batches(part, donor, stage):
                file = ROOT / stage / f"{donor}-{batch_num:04d}.json"
                batch = json.loads(file.read_text())
                assert batch["config"]["revision"] == REV
                prompts = []
                for row, rec in zip(rows, batch["predictions"], strict=True):
                    assert rec["drug"] == row.drug
                    p = f"<bos><|turn>user\n{PREAMBLE}\n\nDrug name: {row.drug.title()}\nDrug SMILES: {row.smiles}\nConcentration: 1 uM\n\nSource: {source}\n\nMean Global prediction: {avg}\nTarget: <turn|>\n<|turn>model\n"
                    assert digest(p) == rec["prompt_sha256"]
                    prompts.append(p)
                    v = signed_prefix(rec["text"], rec["ended"])
                    assert len(v) == 32
                    for c in shifts:
                        val, n = reversal(shifts[c], v)
                        np.testing.assert_allclose(
                            val, donors.loc[(row.drug, donor), c], atol=1e-12
                        )
                        assert n == donors.loc[(row.drug, donor), c + "_genes"]
                    seen.add((row.drug, donor))
                assert digest(json.dumps(prompts)) == batch["config"]["prompts_sha256"]
        assert seen == set(expected)
        for model, nfold, col in [("gan", 9, "gan"), ("fev1", 15, "fev1_sensitivity")]:
            scores = pd.read_csv(ROOT / f"{stage}_{model}_folds.csv.gz")
            keys = ["drug", "donor", "fold", "training_seed"]
            assert (
                not scores.duplicated(keys).any()
                and scores.groupby(keys[:2]).size().eq(nfold).all()
            )
            assert (
                len(scores) == len(expected) * nfold and np.isfinite(scores[col]).all()
            )
            if model == "fev1":
                grouped = scores.assign(weighted=scores[col] * scores.cases).groupby(
                    keys[:2]
                )
                avgscore = grouped.weighted.sum() / grouped.cases.sum()
            else:
                avgscore = scores.groupby(keys[:2])[col].mean()
            np.testing.assert_allclose(
                avgscore, donors.loc[avgscore.index, col], atol=1e-12
            )
        print(
            f"{stage}: verified {len(seen)} individual drug/donor prompts, generated prefixes, and both downstream model ensembles"
        )


if __name__ == "__main__":
    main()

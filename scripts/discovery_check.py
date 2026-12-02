"""Score the rotated CellGemma panel against the frozen discovery and transfer criteria."""

import itertools
import json

import numpy as np
import pandas as pd
from discover import LINES, OUT, transfer
from score import reversal, signed_prefix


def model_scores(panel, shifts):
    rows = []
    donors = ["Emp1", "Emp2", "Emp3"]
    seeds = [17, 43]
    for block, (donor, seed) in enumerate(itertools.product(donors, seeds)):
        batch = json.loads((OUT / "cellgemma" / f"{donor}-{seed}-0.json").read_text())
        cfg = batch["config"]
        entries = batch["predictions"]
        expected = panel[block:] + panel[:block]
        if [r["drug"] for r in entries] != expected or cfg["names"] != expected:
            raise ValueError("Rotated panel does not match the frozen rank order")
        if cfg["donor"] != donor or cfg["seed"] != seed:
            raise ValueError("Inconsistent model inputs")
        for slot, entry in enumerate(entries):
            prefix = signed_prefix(entry["text"], entry["ended"])
            if len(prefix) != 32:
                raise ValueError(
                    f"Incomplete generation for {entry['drug']}, {donor}, {seed}"
                )
            for name, shift in shifts.items():
                score, overlap = reversal(shift, prefix)
                rows.append((entry["drug"], donor, seed, slot, name, overlap, score))
    scores = pd.DataFrame(
        rows,
        columns=["drug", "donor", "seed", "slot", "contrast", "overlap_of_32", "score"],
    )
    if not scores.groupby("drug").slot.nunique().eq(len(panel)).all():
        raise ValueError("Every drug must occupy each batch slot")
    return scores


def main():
    ranks = pd.read_csv(OUT / "discovery_ranks.csv", index_col="drug")
    panel = ranks[ranks.selection.notna()]
    shifts = pd.read_csv("results/disease_signatures.csv.gz", index_col="gene")
    shifts["GSE171541"] = transfer()["GSE171541"]
    # Only the original discovery-gene universe is eligible for the transfer score.
    scores = model_scores(panel.index.tolist(), shifts[["primary", "GSE171541"]])
    scores.to_csv(OUT / "model_draws.csv", index=False)
    donor = (
        scores.groupby(["drug", "donor", "contrast"]).score.mean().unstack("contrast")
    )
    middle = panel.index[panel.selection == "middle"]
    medians = donor.loc[middle].groupby("donor").median()
    above_median = donor.gt(medians, level="donor")
    per_donor = donor.join(above_median.add_suffix("_above_middle"))
    per_donor.to_csv(OUT / "model_donors.csv")

    decisions = panel[["rank", "selection", "familywise_p"]].copy()
    means = donor.groupby("drug").mean().add_prefix("model_")
    counts = above_median.groupby("drug").sum().add_suffix("_above_middle_donors")
    decisions = decisions.join(means).join(counts)
    decisions["model_pass"] = (means > 0).all(axis=1) & (counts >= 2).all(axis=1)
    measured = pd.read_csv(OUT / "transfer.csv")
    pairs = measured.loc[measured.contrast.str.contains("_vs_")].pivot(
        index=["drug", "contrast"], columns="line", values="score"
    )
    if (
        list(pairs.columns) != list(LINES)
        or not pairs.groupby("drug").size().eq(4).all()
    ):
        raise ValueError("Expected both cell lines for all four donor pairs")
    decisions["positive_pairs_both_lines_of_4"] = (
        (pairs > 0).all(axis=1).groupby("drug").sum()
    )
    decisions["nominated"] = (
        decisions.selection.eq("hit")
        & decisions.familywise_p.le(0.05)
        & decisions.positive_pairs_both_lines_of_4.eq(4)
        & decisions.model_pass
    )
    assert np.isfinite(scores.score).all() and scores.overlap_of_32.gt(0).all()
    decisions.to_csv(OUT / "decisions.csv")
    print(decisions.round(4).to_string())


if __name__ == "__main__":
    main()

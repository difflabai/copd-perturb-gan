"""Apply the frozen transition to the previously known treatment and processing contrasts."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from model import cilia_inference as score
from paired_model import HERE, HOLD, SUBJECTS, cohort, save
from panel import GENES


def diagnostic(folder, write):
    from benchmark import NAMES
    from evaluate import experiment

    axes = score.read_axes()
    _, older, v, q, shared, _ = experiment(folder)
    known = pd.read_csv(HERE / "folds.csv")
    rows = []
    gene_rows = []
    forecasts = []
    for profile, _, test in cohort.split():
        f = int(profile[-1])
        donors = v.columns[test].to_list()
        split = known[(known["limit"] == 12) & (known.fold == f)]
        assert set(donors).intersection(SUBJECTS) == {d for d in HOLD[f] if d[0] == "C"}
        assert set(donors).isdisjoint(split[split.role == "train"].donor)
        reference = axes[profile]
        assert v.index.equals(reference.index)
        for name, delta in [("quercetin", q - v), ("reprocessed_vehicle", v - older)]:
            keys = [v.columns[j] for j in test if name == "quercetin" or shared[j]]
            if not keys:
                continue
            x = delta[keys]
            frame = score.scores(x, reference).rename(columns={"exposure": "donor"})
            for row in frame.itertuples():
                ref = reference[row.rule].to_numpy()
                change = x[row.donor].to_numpy()
                scale = (
                    (ref @ change) / (ref @ ref)
                    if row.rule not in ("ridge", "foxj1")
                    else np.nan
                )
                rows.append(
                    (profile, row.donor, name, row.rule, row.genes, row.score, scale)
                )
            m = (
                x.reindex(GENES)
                .rename_axis("gene")
                .reset_index()
                .melt(id_vars="gene", var_name="donor", value_name="delta")
            )
            gene_rows.append(m.assign(profile=profile, contrast=name))
        for cap, path in [(320, cohort.HERE), (8192, cohort.HERE / "extended")]:
            z = pd.read_csv(path / "predicted.csv.gz", index_col="gene")
            r = z[[profile + "_" + n for n in NAMES]].set_axis(NAMES, axis=1)
            forecasts.append(
                score.scores(r, reference).assign(profile=profile, cap=cap)
            )
    table = pd.DataFrame(
        rows,
        columns=["profile", "donor", "contrast", "rule", "genes", "cosine", "fraction"],
    )
    assert not table.duplicated(["donor", "contrast", "rule"]).any()
    assert table.groupby("contrast").donor.nunique().to_dict() == {
        "quercetin": 8,
        "reprocessed_vehicle": 7,
    }
    paired = (
        table.pivot(
            index=["donor", "profile", "rule"], columns="contrast", values="cosine"
        )
        .dropna()
        .reset_index()
    )
    paired["difference"] = paired.quercetin - paired.reprocessed_vehicle
    assert len(paired) == 7 * len(score.TRANSITION)
    predicted = pd.concat(forecasts, ignore_index=True)
    summary = predicted.groupby(
        ["exposure", "rule", "cap"], as_index=False
    ).score.mean()
    summary["rank"] = summary.groupby(["cap", "rule"]).score.rank(ascending=False)
    save("quercetin.csv", table, write)
    save("processing.csv", paired, write)
    save("quercetin_genes.csv", pd.concat(gene_rows, ignore_index=True), write)
    save("forecasts.csv", predicted, write)
    save("diagnostic.csv", summary, write)
    print(
        table.groupby(["contrast", "rule"])
        .cosine.agg(["mean", lambda x: (x > 0).sum()])
        .round(4)
        .to_string()
    )
    print(
        summary.query("exposure=='quercetin'")
        .pivot(index="rule", columns="cap", values="rank")
        .to_string()
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    diagnostic(args.folder, args.write)

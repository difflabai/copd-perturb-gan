"""Exact two-cohort label permutation diagnostic for the 355-drug search."""

import itertools

import numpy as np
import pandas as pd
from discover import transfer_expression
from expanded_generate import ROOT
from expanded_score import PANEL, runs
from score import read_norm


def unit_directions(matrix, meta):
    choices = []
    for _, group in meta.groupby("wave"):
        choices.append(itertools.combinations(group.index, int(group.case.sum())))
    vecs = []
    observed = None
    for idx, groups in enumerate(itertools.product(*choices)):
        cases = set(itertools.chain.from_iterable(groups))
        if cases == set(meta.index[meta.case]):
            observed = idx
        mask = np.array([s in cases for s in matrix.columns])
        d = matrix.loc[:, ~mask].mean(axis=1) - matrix.loc[:, mask].mean(axis=1)
        vecs.append(d.to_numpy() / np.linalg.norm(d))
    assert observed is not None
    return np.stack(vecs), observed


def main():
    rank = pd.read_csv(ROOT / "screen_ranks.csv", index_col="drug")
    panel = pd.read_csv(PANEL, index_col="drug")
    predictions = runs(panel, "screen")
    first = read_norm("primary")
    second, subjects = transfer_expression()
    genes = pd.read_csv("results/disease_signatures.csv.gz", usecols=["gene"]).gene
    common = pd.Index(genes).intersection(second.index)
    fitmeta = pd.read_csv("results/cohort.csv", index_col="donor").loc[first.columns]
    fitted = pd.DataFrame(
        {"case": fitmeta.group.eq("COPD"), "wave": fitmeta.sample_wave}
    )
    transfer_meta = subjects.set_index("donor").loc[second.columns]
    a, ai = unit_directions(first.loc[common], fitted)
    b, bi = unit_directions(
        second.loc[common], pd.DataFrame({"case": transfer_meta.copd, "wave": "one"})
    )
    v = predictions.reindex(columns=common, fill_value=0).to_numpy()
    n = np.linalg.norm(v, axis=1, keepdims=True)
    unit = np.divide(v, n, out=np.zeros_like(v), where=n > 0)
    vdrug = (
        pd.DataFrame(unit, index=predictions.index)
        .groupby("drug")
        .mean()
        .loc[rank.index]
        .to_numpy()
    )
    s1, s2 = vdrug @ a.T, vdrug @ b.T
    obs = np.minimum(s1[:, ai], s2[:, bi])
    np.testing.assert_allclose(obs, rank.worst_human, atol=1e-12)
    all_scores = np.minimum(s1[:, :, None], s2[:, None, :])
    maxima = all_scores.max(axis=0)
    assert maxima.shape == (225, 6)
    report = pd.DataFrame(
        {
            "rank": rank["rank"],
            "minimum_human": obs,
            "permutations": maxima.size,
            "max_score_at_least_observed": [(maxima >= s - 1e-12).sum() for s in obs],
        },
        index=rank.index,
    )
    report["familywise_p"] = report.max_score_at_least_observed / maxima.size
    report.to_csv(ROOT / "label_permutation.csv")
    print(
        "Minimum familywise p",
        report.familywise_p.min(),
        "for",
        len(report),
        "structures",
    )


if __name__ == "__main__":
    main()

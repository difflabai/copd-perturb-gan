"""Can CellGemma identify the actual randomized add-on drug from patient airway RNA?"""

import json

import numpy as np
import pandas as pd
from disarm import ARMS, POST, PRE, cohort, expression
from expanded_generate import ROOT
from expanded_score import PANEL, runs


def main():
    panel = pd.read_csv(PANEL, index_col="drug")
    signed = runs(panel, "screen")
    pairs = cohort().dropna(subset=[PRE, POST])
    change, _ = expression(pairs)
    shared = signed.columns.intersection(change.index)
    v = signed.loc[:, shared].to_numpy()
    length = np.linalg.norm(v, axis=1, keepdims=True)
    unit = np.divide(v, length, out=np.zeros_like(v), where=length > 0)
    profiles = (
        pd.DataFrame(unit, index=signed.index, columns=shared).groupby("drug").mean()
    )
    arms = [change.loc[:, pairs.index[pairs.treatment.eq(arm)]] for arm in ARMS]
    observed = arms[0].mean(axis=1) - arms[1].mean(axis=1)
    scores = (profiles @ observed.loc[shared]) / np.linalg.norm(observed)
    scores = scores.sort_values(ascending=False)
    table = scores.rename("cosine").to_frame()
    table["rank"] = scores.rank(ascending=False, method="min").astype(int)
    table.to_csv(ROOT / "disarm_identity.csv")
    # The common norm of the observed expression change cancels for each ranking.
    participant_projection = [
        profiles.to_numpy() @ a.loc[shared].to_numpy() for a in arms
    ]
    rng = np.random.default_rng(20261203)
    means = []
    for proj in participant_projection:
        n = proj.shape[1]
        freq = rng.multinomial(n, np.repeat(1 / n, n), size=2000).T / n
        means.append(proj @ freq)
    effect = means[0] - means[1]
    bud = profiles.index.get_loc("budesonide")
    boot_rank = (effect > effect[bud]).sum(axis=0) + 1
    info = {
        "randomized_addon": "budesonide",
        "drugs": len(table),
        "observed_rank": int(table.loc["budesonide", "rank"]),
        "rank_bootstrap_central95": np.quantile(
            boot_rank, [0.025, 0.975], method="nearest"
        ).tolist(),
        "paired_trial_subjects": [v.shape[1] for v in arms],
        "eligible_genes": len(observed),
        "genes_with_any_model_output": len(shared),
        "bootstrap_draws": len(boot_rank),
    }
    (ROOT / "disarm_identity.json").write_text(json.dumps(info, indent=2) + "\n")
    print(info)


if __name__ == "__main__":
    main()

"""The full ingredient ranking with repeat selections and measured RNA coverage."""

import pandas as pd

STUDY = "copd"


def catalogue(repo):
    catalog = pd.read_csv(repo / "data/expanded_compounds.csv")
    root = repo / "results/expanded"
    ranked = pd.read_csv(root / "screen_ranks.csv")
    repeats = pd.concat(
        [
            pd.read_csv(root / f)
            for f in ("repeat_decisions.csv", "gate_repeat_decisions.csv")
        ]
    )
    out = ranked[
        [
            "drug",
            "rank",
            "measured_lines",
            "worst_human",
            "direction_gate",
            "measured_A549_primary",
            "measured_A549_GSE171541",
        ]
    ].merge(catalog[["drug", "smiles"]], on="drug", validate="one_to_one")
    return out.merge(
        repeats[["drug", "selection"]], how="left", on="drug", validate="one_to_one"
    ).rename(columns={"drug": "name", "selection": "group"})

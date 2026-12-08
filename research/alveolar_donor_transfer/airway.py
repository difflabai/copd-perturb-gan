"""Project a randomized paired airway RNA experiment onto frozen alveolar directions."""

import argparse
import json

import numpy as np
import pandas as pd
from distributions import ROOT, output

# The study module makes the repository analysis scripts importable.
# isort: split
from disarm import POST, PRE, cohort, expression, summarize


def evaluate():
    pairs = cohort().dropna(subset=[PRE, POST])
    delta, info = expression(pairs)
    directions = pd.read_csv(ROOT / "gene_directions.csv", index_col="gene")
    eligible = directions.index.intersection(delta.index)
    raw = directions.loc[eligible]
    weights = raw.div(np.linalg.norm(raw, axis=0))
    scores = pairs[["treatment", "smoking_status"]].join(
        delta.loc[eligible].T @ weights
    )
    scores["primary_minus_empirical"] = scores.primary - scores.empirical
    metrics = [*weights, "primary_minus_empirical"]
    estimates = summarize(scores, metrics)
    assert len(scores) == 36 and len(eligible) > 0
    info.update(
        {
            "total_direction_genes": len(directions),
            "shared_genes": len(eligible),
            "fraction_squared_weight_retained": (
                raw.pow(2).sum() / directions.pow(2).sum()
            ).to_dict(),
        }
    )
    return {
        "airway_participants.csv": scores.reset_index(),
        "airway_effects.csv": estimates,
    }, info


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    tables, info = evaluate()
    output(tables, args.write)
    data = json.dumps(info, indent=2, sort_keys=True) + "\n"
    path = ROOT / "airway_coverage.json"
    if args.write:
        path.write_text(data)
    else:
        assert data == path.read_text()
    print(
        "Reproduced trial-arm differences in paired RNA change and matched-method contrasts."
    )

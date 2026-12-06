"""Freeze mortality forecasts for SUMMIT separately from its combination arm."""

import argparse
import sys

import numpy as np
import pandas as pd
from forecast import counts, design, rules
from regimen import ARMS, ROOT
from scipy.special import expit, logit
from scipy.stats import binomtest

sys.path.append(str(ROOT.parent))
from dose_retention.evaluate import mover


def freeze():
    ext = pd.read_csv(ROOT / "summit_anchors.csv").set_index("arm")
    if set(ext.index) != set(ARMS) or len(ext) != 3:
        raise ValueError("Expected the three external source arms")
    rates = (ext.deaths / ext.participants).loc[list(ARMS)].to_numpy()
    c, a, b = rates
    distributions = np.column_stack((1 - rates, rates))
    predictions = {name: p[1] for name, p in rules(distributions).items()}
    predictions.update(
        {
            "neither": c,
            "first alone": a,
            "second alone": b,
            "mean of single agents": (a + b) / 2,
        }
    )
    rows = [
        {"source": "external rates", "rule": rule, "forecast": p}
        for rule, p in predictions.items()
    ]
    _, _, event = design()
    index = counts("first")
    baseline = index[event].sum() / index.sum()
    for row in pd.read_csv(ROOT / "frozen.csv").itertuples():
        p = expit(
            logit(a)
            + logit(np.clip(row.primary_risk, 1e-12, 1 - 1e-12))
            - logit(baseline)
        )
        rows.append({"source": "TORCH " + row.source, "rule": row.rule, "forecast": p})
    pd.DataFrame(rows).to_csv(
        ROOT / "summit_frozen.csv", index=False, float_format="%.15g"
    )


def score():
    ext = (
        pd.concat(
            [
                pd.read_csv(ROOT / "summit_anchors.csv"),
                pd.read_csv(ROOT / "summit_both.csv"),
            ]
        )
        .set_index("arm")
        .loc[[*ARMS, "both"]]
    )
    r = (ext.deaths / ext.participants).to_numpy()
    ci = np.array(
        [
            binomtest(y, n).proportion_ci(method="wilson")
            for y, n in zip(ext.deaths, ext.participants)
        ]
    )
    rows = []
    for name, coef in {
        "both minus neither": [-1, 0, 0, 1],
        "both minus first": [0, -1, 0, 1],
        "both minus second": [0, 0, -1, 1],
        "additive interaction": [1, -1, -1, 1],
    }.items():
        w = np.array(coef)
        lo, hi = mover(w, r, ci)
        rows.append({"contrast": name, "estimate": w @ r, "lower95": lo, "upper95": hi})
    pd.DataFrame(rows).to_csv(
        ROOT / "summit_contrasts.csv", index=False, float_format="%.12g"
    )
    frozen = pd.read_csv(ROOT / "summit_frozen.csv")
    frozen["observed"] = r[-1]
    frozen["absolute_error_pp"] = 100 * (frozen.forecast - r[-1]).abs()
    frozen.to_csv(ROOT / "summit_scores.csv", index=False, float_format="%.12g")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["freeze", "score"])
    if parser.parse_args().command == "freeze":
        freeze()
    else:
        score()

"""Compare registered symptom changes and completion in the two independent trials."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binomtest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dose_retention.evaluate import mover
from validate import ROOT, read_counts


def main():
    symptoms = pd.read_csv(ROOT / "symptoms.csv")
    symptoms["add_formoterol"] = symptoms.both - symptoms["first"]
    symptoms["add_aclidinium"] = symptoms.both - symptoms.second
    symptoms["additive_forecast"] = (
        symptoms["first"] + symptoms.second - symptoms.neither
    )
    symptoms["interaction"] = symptoms.both - symptoms.additive_forecast
    symptoms.to_csv(ROOT / "symptom_contrasts.csv", index=False, float_format="%.12g")
    data = np.stack(
        [read_counts(t, a) for t in ["acliform", "augment"] for a in ["first", "both"]]
    )
    y = data[:, 0]
    n = data.sum(axis=1)
    r = y / n
    intervals = np.array(
        [binomtest(x, m).proportion_ci(method="wilson") for x, m in zip(y, n)]
    )
    rows = []
    for contrast, w in [
        ("equal-trial average incremental completion", [-0.5, 0.5, -0.5, 0.5]),
        ("AUGMENT minus ACLIFORM incremental completion", [1, -1, -1, 1]),
    ]:
        w = np.array(w)
        lo, hi = mover(w, r, intervals)
        rows.append(
            {"contrast": contrast, "difference": w @ r, "lower95": lo, "upper95": hi}
        )
    pd.DataFrame(rows).to_csv(
        ROOT / "completion_replication.csv", index=False, float_format="%.12g"
    )


if __name__ == "__main__":
    main()

"""Compare five-slot rankings with actual RNA measurements in two lung cell lines."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
SCREEN = ROOT.parents[1] / "results/expanded"


def evaluate():
    score = (
        pd.read_csv(ROOT / "drug_forecasts.csv")
        .query("stage == 'screen'")
        .set_index("drug")
    )
    trial = pd.read_csv(SCREEN / "screen_ranks.csv").set_index("drug")
    assert score.index.is_unique and set(score.index) == set(trial.index)
    panel = score.join(
        trial[
            [
                "worst_human",
                "gan",
                "empirical",
                *[
                    f"measured_{line}_{target}"
                    for line in ("A549", "HCC515")
                    for target in ("primary", "GSE171541")
                ],
            ]
        ],
        rsuffix="_historical",
    ).dropna()
    assert len(panel) == 55
    np.testing.assert_allclose(
        panel.empirical, panel.empirical_historical, rtol=1e-5, atol=2e-6
    )
    out = []
    panel.index.name = "drug"
    panel = panel.reset_index()
    for test, source in [("HCC515", "A549"), ("A549", "HCC515")]:
        metrics = [f"measured_{test}_{ref}" for ref in ("primary", "GSE171541")]
        panel["hit"] = panel[metrics].gt(0).all(axis=1)
        panel["measured_source"] = panel[
            [f"measured_{source}_{ref}" for ref in ("primary", "GSE171541")]
        ].min(axis=1)
        for method in [
            "primary",
            "challenger",
            "empirical",
            "worst_human",
            "gan",
            "measured_source",
        ]:
            rank = panel.sort_values([method, "drug"], ascending=[False, True]).head(5)
            out.append(
                {
                    "test": test,
                    "method": method,
                    "picks": rank.drug.tolist(),
                    "hits": rank.loc[rank.hit, "drug"].tolist(),
                    "eligible_hits": int(panel.hit.sum()),
                    "eligible": len(panel),
                }
            )
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    result = json.dumps(evaluate(), indent=2) + "\n"
    path = ROOT / "five_drug_results.json"
    if p.parse_args().write:
        path.write_text(result)
    else:
        assert result == path.read_text()
    print("Verified five-slot selections and outcomes in both line directions.")

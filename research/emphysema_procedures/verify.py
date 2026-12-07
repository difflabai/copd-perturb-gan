"""Independent checks on outcome pairing, missingness and the model scores."""

import json
from itertools import product

import numpy as np
from numpy.testing import assert_allclose
from scipy.optimize import linear_sum_assignment
from sources import ROOT


def main():
    bars = json.loads((ROOT / "celeb_bars.json").read_text())
    result = json.loads((ROOT / "results.json").read_text())
    forecasts = json.loads((ROOT / "forecasts.json").read_text())
    a, b = [np.array(bars["cat"][name]["changes"]) for name in ("surgery", "valves")]
    assert (len(a), len(b), np.sum(a <= -2), np.sum(b <= -2)) == (25, 34, 17, 14)
    assert len(bars["dyspnoea"]["valves"]["changes"]) == 35
    assert_allclose(
        [np.median(a), np.median(b), np.median(np.subtract.outer(b, a))], [-7, -1, 5]
    )
    # At common denominator 850, pairing replicated empirical atoms is an assignment problem.
    # Pairing does not add independent observations.
    u, v = np.repeat(a, len(b)), np.repeat(b, len(a))
    gains = (v[None, :] - u[:, None] >= 2).astype(int)
    bounds = []
    for maximize in (False, True):
        i, j = linear_sum_assignment(gains, maximize=maximize)
        bounds.append(gains[i, j].mean())
    assert_allclose(
        bounds, result["cat"]["individual_coupling_bounds_if_marginals_apply"]
    )
    differences = [
        (17 + extra_s) / 41 - (14 + extra_v) / 47
        for extra_s, extra_v in product(range(15), range(13))
    ]
    assert_allclose(
        [min(differences), max(differences)], result["cat"]["missingness_rd_bounds"]
    )
    for key, threshold in [("cat", -2), ("dyspnoea", -1)]:
        observed = (np.array(bars[key]["valves"]["changes"]) <= threshold).astype(float)
        for m, p in forecasts[key].items():
            assert_allclose(
                ((p - observed) ** 2).mean(),
                result["celeb_scores"][key][m]["brier_assessed"],
            )
    for endpoint in ("cat", "dyspnoea", "paired"):
        for variant in ("primary", "challenger"):
            for seed in (22, 251):
                key = f"{endpoint}-{variant}-{seed}"
                fit = json.loads((ROOT / "fits" / (key + ".json")).read_text())
                with np.load(
                    ROOT / "weights" / (key + ".npz"), allow_pickle=False
                ) as w:
                    draws = w["draws"]
                    if endpoint == "paired":
                        counts = (
                            (draws[0, :, 1] * 100 <= -4) & (draws[0, :, 2] * 500 >= 25)
                        ).sum()
                        assert counts / 4096 == fit["probabilities"]["health4_walk25"]
                    else:
                        assert (draws[1] > 0).sum() / 4096 == fit["probabilities"][
                            "valves"
                        ]
    print(
        "Verified matching bounds, randomized denominators, trial scores and every archived readout"
    )


if __name__ == "__main__":
    main()

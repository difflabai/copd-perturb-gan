"""Compare ordinal effect bounds before and after conditioning on baseline strata."""

import numpy as np
import pandas as pd
from analyze import ARMS, ROOT, write
from bounds import sharp

records = []
thresholds = []
groups = pd.read_csv(ROOT / "subgroups.csv")
trials = pd.read_csv(ROOT / "trials.csv")
for (trial, factor), frame in groups.groupby(["trial", "factor"], sort=False):
    ordered = frame.set_index("arm").loc[list(ARMS)]
    cols = ["below_4", "4_to_below_8", "8_to_below_12", "at_least_12"]
    sub = ordered[cols].to_numpy()
    entire = (
        trials.loc[trials.trial == trial]
        .set_index("arm")
        .loc[list(ARMS), cols]
        .to_numpy()
    )
    parts = np.stack([sub, entire - sub])
    if (parts < 0).any() or (parts.sum(axis=2) == 0).any():
        raise ValueError("Invalid partition")
    weights = parts.sum(axis=(1, 2)) / parts.sum()
    prob = parts / parts.sum(axis=2, keepdims=True)
    marginal = sharp(np.average(prob, axis=0, weights=weights))
    conditional = [sharp(q) for q in prob]
    for event, before in marginal.items():
        after = np.average([one[event] for one in conditional], axis=0, weights=weights)
        if after[0] < before[0] - 1e-8 or after[1] > before[1] + 1e-8:
            raise ValueError("Conditioning widened standardized bounds")
        records.append(
            {
                "trial": trial,
                "factor": factor,
                "event": event,
                "first_stratum_weight": weights[0],
                "marginal_lower": before[0],
                "marginal_upper": before[1],
                "conditional_lower": after[0],
                "conditional_upper": after[1],
            }
        )
    for label, ns in zip(
        [ordered.stratum.iloc[0], ordered.complement.iloc[0]], parts, strict=True
    ):
        for cut in (1, 2, 3):
            counts = ns[:, cut:].sum(axis=1)
            n = ns.sum(axis=1)
            risk = counts / n
            thresholds.append(
                {
                    "trial": trial,
                    "factor": factor,
                    "stratum": label,
                    "threshold": 4 * cut,
                    "active": counts[0],
                    "active_n": n[0],
                    "control": counts[1],
                    "control_n": n[1],
                    "risk_difference": risk[0] - risk[1],
                }
            )
write("stratified_bounds", records)
write("stratified_thresholds", thresholds)

"""Check how well the fitted source curves recover the published >100 mL rates."""

import argparse
import json

import numpy as np
import pandas as pd
from fit import SPEC_FILE
from forecast import GRID, direct, readout, weights
from source import ARMS, COUNTS, HERE, table


def checks(write):
    spec = json.loads(SPEC_FILE.read_bytes())
    rows = []
    missing = []
    for arm, count in zip(ARMS, [18, 29], strict=True):
        grid, _ = direct(arm)
        w = np.array(COUNTS[arm]) / sum(COUNTS[arm])
        preds = []
        for seed in spec["seeds"]:
            with np.load(HERE / "weights" / f"{arm}-primary-{seed}.npz") as a:
                preds.append(readout(a["draws_3000"], a["mean"], a["sd"]))
        for method, pred in [
            ("piecewise", grid),
            ("primary_3000", np.mean(preds, axis=0)),
        ]:
            rows.append(
                {
                    "arm": arm,
                    "method": method,
                    "reported_over_100": count / 70,
                    "forecast_over_100": w @ (pred > 100).mean(1),
                    "reported_adjusted_mean_ml": 23.2 if arm == ARMS[0] else 72.3,
                    "estimated_unadjusted_mean_ml": w @ pred.mean(1),
                }
            )
        raw = pd.read_csv(HERE / "source_knots.csv")
        arm_data = raw[raw.arm == arm]
        incomplete = int(arm_data.groupby("bin").size().idxmin())
        g = arm_data[arm_data.bin == incomplete]
        for edge in (0.25, 0.75):
            patched = grid.copy()
            q, y = g[["q", "change_ml"]].to_numpy().T
            val = y[q == edge].item()
            order = np.argsort(np.r_[q, 0.5])
            patched[incomplete] = np.interp(
                GRID, np.r_[q, 0.5][order], np.r_[y, val][order]
            )
            missing.append(
                {
                    "arm": arm,
                    "imputed_median_at_quantile": edge,
                    "mean_ml": weights(0.75) @ patched.mean(1),
                    "response": weights(0.75) @ (patched >= 80).mean(1),
                }
            )
    table(pd.DataFrame(rows), "source_check.csv", write)
    table(pd.DataFrame(missing), "unresolved_medians.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    checks(p.parse_args().write)

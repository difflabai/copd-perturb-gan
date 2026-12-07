"""Audit risk-table margins and bracket grouped Greenwood RMST sampling errors."""

import argparse
import csv
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
# Chandra Figure 1, surgery and medical rows, years 0, 2, 4, 6, 8 and 10.
AT_RISK = {
    "A1": [[134, 115, 81, 54, 21, 4], [150, 120, 98, 69, 31, 3]],
    "A2": [[90, 83, 68, 50, 20, 3], [112, 87, 60, 38, 13, 2]],
    "A3": [[44, 38, 31, 20, 12, 1], [38, 29, 22, 17, 9, 3]],
    "B1": [[199, 176, 152, 120, 55, 13], [205, 185, 154, 115, 51, 12]],
    "B2": [[139, 124, 112, 94, 45, 10], [139, 127, 108, 83, 37, 9]],
    "B3": [[60, 53, 41, 27, 11, 4], [66, 59, 47, 33, 15, 4]],
}


def arm(rows, risk, horizon):
    points = rows[rows[:, 0] < horizon]
    t, p = points.T
    s = 1 - p
    widths = np.diff(np.r_[t, horizon])
    tails = np.cumsum((s * widths)[::-1])[::-1]
    # Each plotted jump could comprise ties. Greenwood's d/[Y(Y-d)]
    # becomes the relative jump (S_before-S_after)/S_after divided by Y.
    step = np.diff(p) / s[1:]
    bin_index = np.floor(t[1:] / 2).astype(int)
    # Allow one extra person either way given rounding and printed risk rows.
    upper_risk = np.minimum(risk[0], risk[bin_index] + 1)
    lower_risk = np.maximum(1, risk[bin_index + 1] - 1)
    v = step * tails[1:] ** 2
    return float(tails[0]), float(np.sum(v / upper_risk)), float(np.sum(v / lower_risk))


def main():
    with (ROOT / "mortality_steps.csv").open() as f:
        rows = list(csv.DictReader(f))
    data = {
        (p, a): np.array(
            [
                (float(r["year"]), float(r["cumulative_mortality"]))
                for r in rows
                if r["panel"] == p and r["arm"] == a
            ]
        )
        for p in AT_RISK
        for a in ["surgery", "medical"]
    }
    printed = {
        key: (
            np.add(AT_RISK[key + "2"], AT_RISK[key + "3"]) - AT_RISK[key + "1"]
        ).tolist()
        for key in ["A", "B"]
    }
    out = {
        "risk_rows_surgery_then_medical": AT_RISK,
        "sum_of_subgroups_minus_pooled_risk_rows": printed,
        "months_alive": {},
    }
    for panel in ["A2", "A3", "B2", "B3"]:
        by_time = {}
        for year in (1, 3, 5, 7):
            arms = [
                arm(data[panel, a], np.array(risk), year)
                for a, risk in zip(["surgery", "medical"], AT_RISK[panel], strict=True)
            ]
            diff = 12 * (arms[0][0] - arms[1][0])
            se = 12 * np.sqrt(np.sum([a[1:] for a in arms], axis=0))
            by_time[str(year)] = {
                "difference": float(diff),
                "grouped_se_range": se.tolist(),
                "wider_normal_interval": [
                    float(diff - 1.96 * se[1]),
                    float(diff + 1.96 * se[1]),
                ],
            }
        out["months_alive"][panel] = by_time
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    txt = json.dumps(main(), indent=2, allow_nan=False) + "\n"
    file = ROOT / "survival_uncertainty.json"
    if args.write:
        file.write_text(txt)
    elif file.read_text() != txt:
        raise ValueError("Risk table and sampling sensitivity differ")
    print(
        "Verified pooled versus split risk-table margins and grouped variance sensitivities"
    )

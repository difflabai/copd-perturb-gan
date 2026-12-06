"""Compare the recorded 90-day mortality contrasts in disjoint admission groups."""

import csv
import math
from pathlib import Path
from statistics import NormalDist

ROOT = Path(__file__).resolve().parent


def main():
    with (ROOT / "parent_trial.csv").open() as stream:
        parent = {
            r["arm"]: (int(r["deaths"]), int(r["total"]))
            for r in csv.DictReader(stream)
        }
    with (ROOT / "evaluation.csv").open() as stream:
        copd = {
            r["arm"]: (int(r["events"]), int(r["total"]))
            for r in csv.DictReader(stream)
            if r["setting"] == "day-90"
        }
    if parent.keys() != copd.keys() or len(parent) != 2:
        raise ValueError("Parent and subgroup arms must match")
    other = {
        a: (deaths - copd[a][0], total - copd[a][1])
        for a, (deaths, total) in parent.items()
    }
    rows = []
    variances = []
    for label, groups in [("COPD", copd), ("remaining participants", other)]:
        a, n = groups["HP-HMB"]
        c, m = groups["placebo"]
        if not (0 < a < n and 0 < c < m):
            raise ValueError("Each disjoint group needs events and survivors")
        rr = (a / n) / (c / m)
        rows.append(
            {
                "group": label,
                "active_deaths": a,
                "active_n": n,
                "control_deaths": c,
                "control_n": m,
                "risk_ratio": rr,
                "risk_difference": a / n - c / m,
            }
        )
        variances.append(1 / a - 1 / n + 1 / c - 1 / m)
    ratio = rows[0]["risk_ratio"] / rows[1]["risk_ratio"]
    half = NormalDist().inv_cdf(0.975) * math.sqrt(sum(variances))
    for name, values in [
        ("subgroups.csv", rows),
        (
            "interaction.csv",
            [
                {
                    "ratio_of_risk_ratios": ratio,
                    "lower95": ratio * math.exp(-half),
                    "upper95": ratio * math.exp(half),
                }
            ],
        ),
    ]:
        with (ROOT / name).open("w") as stream:
            w = csv.DictWriter(stream, fieldnames=values[0], lineterminator="\n")
            w.writeheader()
            w.writerows(values)


if __name__ == "__main__":
    main()

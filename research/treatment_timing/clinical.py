"""Calculate additional clinical endpoints from their reported trial data."""

import json
import sys

from forecast import ROOT, design, read

sys.path.insert(0, str(ROOT.parent / "local_risk"))
from calibrate import observed_effect


def direct():
    _, arms, _ = design()
    groups = {}
    for row in read("clinical_counts.csv"):
        groups.setdefault(row["outcome"], {})[row["arm"]] = (
            int(row["events"]),
            int(row["total"]),
        )
    return {
        key: observed_effect(*values[arms[0]], *values[arms[1]])
        for key, values in groups.items()
    }


def save(result):
    (ROOT / "clinical.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )


def main():
    steps = {"NIV": [], "control": []}
    for row in read("curve_steps.csv"):
        steps[row["arm"]].append(
            tuple(
                float(row[k])
                for k in ("start_month", "end_month", "admission_free_probability")
            )
        )
    rmst = {}
    checked = {}
    for arm, parts in steps.items():
        if (
            parts[0][0] != 0
            or parts[-1][1] != 12
            or any(left >= right or not 0 <= surv <= 1 for left, right, surv in parts)
        ):
            raise ValueError("Invalid curve domain")
        if any(b != l or s < t for (_, b, s), (l, _, t) in zip(parts, parts[1:])):
            raise ValueError("Invalid survival steps")
        checked[arm] = dict(
            median_months=next(l for l, r, s in parts if s <= 0.5),
            risk_by_12=1 - parts[-1][2],
        )
    for horizon in (3, 6, 12):
        means = {
            arm: sum(
                max(0, min(right, horizon) - left) * surv for left, right, surv in parts
            )
            for arm, parts in steps.items()
        }
        delta = means["NIV"] - means["control"]
        rmst[str(horizon)] = dict(
            **means, difference_months=delta, approximate_days=delta * 365.25 / 12
        )
    save(
        dict(
            clinical_differences=direct(),
            figure_checks=checked,
            restricted_mean_months_before_readmission_or_death=rmst,
        )
    )


if __name__ == "__main__":
    main()

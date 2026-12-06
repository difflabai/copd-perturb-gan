"""Estimate benefit and exposure of nested prescribing rules from published Figure 3."""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent


def main():
    groups = pd.read_csv(ROOT / "tertiles.csv").sort_values("predicted_benefit_group")
    n = groups.placebo_n + groups.active_n
    if n.sum() != 83 or list(groups.predicted_benefit_group) != [1, 2, 3]:
        raise ValueError("unexpected COLUMBUS complete-case tertiles")
    contribution = n / n.sum() * groups.fewer_events_per_person_year
    rows = []
    for limit in range(4):
        included = groups.predicted_benefit_group <= limit
        benefit = contribution[included].sum()
        rows.append(
            dict(
                tertiles_treated=limit,
                eligible_people=int(n.sum()),
                treated_people=int(n[included].sum()),
                treated_fraction=n[included].sum() / n.sum(),
                events_prevented_per_100_eligible_person_years=100 * benefit,
                fraction_of_treat_all_benefit=benefit / contribution.sum(),
            )
        )
    pd.DataFrame(rows).to_csv(ROOT / "selection.csv", index=False, float_format="%.10g")


if __name__ == "__main__":
    main()

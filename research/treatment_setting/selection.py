"""Estimate benefit and exposure of nested prescribing rules from published COLUMBUS tertiles."""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent


def evaluate(rule, groups):
    groups = groups.sort_values("predicted_benefit_group")
    n = groups.placebo_n + groups.active_n
    if (n <= 0).any() or list(groups.predicted_benefit_group) != [1, 2, 3]:
        raise ValueError(f"invalid tertiles for {rule}")
    contribution = n / n.sum() * groups.fewer_events_per_person_year
    all_benefit = contribution.sum()
    for limit in range(4):
        included = groups.predicted_benefit_group <= limit
        treated_fraction = n[included].sum() / n.sum()
        benefit = contribution[included].sum()
        yield dict(
            rule=rule,
            tertiles_treated=limit,
            eligible_people=int(n.sum()),
            treated_people=int(n[included].sum()),
            treated_fraction=treated_fraction,
            events_prevented_per_100_eligible_person_years=100 * benefit,
            fraction_of_treat_all_benefit=benefit / all_benefit,
            uniform_allocation_prevented_per_100=100 * treated_fraction * all_benefit,
        )


def main():
    source = pd.read_csv(ROOT / "tertiles.csv")
    rows = [
        row
        for rule, groups in source.groupby("rule", sort=False)
        for row in evaluate(rule, groups)
    ]
    pd.DataFrame(rows).to_csv(ROOT / "selection.csv", index=False, float_format="%.10g")


if __name__ == "__main__":
    main()

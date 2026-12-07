"""Compare CAPTURE's implied referrals and missed cases at the validation prevalence."""

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from clinical_events.evaluate import read, table
from regimen_decisions.evaluate import fmt


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    write = cli.parse_args().write
    rows = {r["condition"]: r for r in read(HERE / "validation.csv")}
    cases, others = rows["clinically significant COPD"], rows["other"]
    cases_pos, cases_neg = int(cases["screen_positive"]), int(cases["screen_negative"])
    other_pos, other_neg = (
        int(others["screen_positive"]),
        int(others["screen_negative"]),
    )
    n_case, n_other = cases_pos + cases_neg, other_pos + other_neg
    original, alternative = read(HERE / "performance.csv")
    rules = [
        (r["rule"], float(r["sensitivity"]), float(r["specificity"]))
        for r in (original, alternative)
    ]
    rules.insert(1, ("observed validation", cases_pos / n_case, other_neg / n_other))
    out = []
    for name, sensitivity, specificity in rules:
        hits = n_case * sensitivity
        extra = n_other * (1 - specificity)
        workload = hits + extra
        missed = n_case - hits
        out.append(
            [
                name,
                *map(
                    fmt,
                    (
                        sensitivity,
                        specificity,
                        workload,
                        hits,
                        extra,
                        missed,
                        hits / workload,
                        missed / (n_case + n_other - workload),
                    ),
                ),
            ]
        )
    table(
        HERE / "referrals.csv",
        [
            "rule",
            "sensitivity",
            "specificity",
            "screen_positive",
            "true_positive",
            "false_positive",
            "missed_cases",
            "risk_if_positive",
            "risk_if_negative",
        ],
        out,
        write,
    )


if __name__ == "__main__":
    main()

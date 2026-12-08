"""Test whether the outpatient risks could describe the hospital trial under any source case mix."""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "risk_readout"))
from calibrate import read, table


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    source = ROOT.parent / "risk_readout"
    counts = read(source / "development.csv")
    high_fraction = sum(
        int(r["total"]) for r in counts if r["subgroup"] == "high"
    ) / sum(int(r["total"]) for r in counts)
    predictions = {}
    for r in read(source / "forecasts.csv"):
        predictions.setdefault(r["method"], {})[r["subgroup"], r["arm"]] = float(
            r["probability"]
        )
    hospital = read(ROOT / "observed.csv")
    outpatient = [
        r for r in read(source / "evaluation.csv") if r["subgroup"] == "overall"
    ]
    comparisons = []
    for cohort, rows in (("CORTICO-COP", hospital), ("STARR2", outpatient)):
        observed = {r["arm"]: int(r["events"]) / int(r["total"]) for r in rows}
        observed["difference"] = observed["active"] - observed["comparator"]
        for method, p in predictions.items():
            for outcome in ("active", "comparator", "difference"):
                risks = [
                    (
                        p[g, "active"] - p[g, "comparator"]
                        if outcome == "difference"
                        else p[g, outcome]
                    )
                    for g in ("low", "high")
                ]
                lo, hi = min(risks), max(risks)
                p_source = (1 - high_fraction) * risks[0] + high_fraction * risks[1]
                actual = observed[outcome]
                gap = max(lo - actual, actual - hi, 0)
                comparisons.append(
                    [
                        cohort,
                        method,
                        outcome,
                        *[f"{100 * x:.5f}" for x in (p_source, lo, hi, actual, gap)],
                    ]
                )
    table(
        ROOT / "case_mix.csv",
        [
            "trial",
            "method",
            "quantity",
            "source_mix_pct",
            "min_pct",
            "max_pct",
            "observed_pct",
            "distance_from_range_pp",
        ],
        comparisons,
        args.write,
    )


if __name__ == "__main__":
    main()

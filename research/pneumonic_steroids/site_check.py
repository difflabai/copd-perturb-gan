"""Explore whether the pooled wheeze association repeats across hospital sets."""

import argparse
from pathlib import Path

import pandas as pd
from associations import associations
from cohort import cohort, endpoints, save, source

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    path = source(args.cache)
    admissions = endpoints(path, cohort(path), development_only=False)
    tables = []
    for name, keep in [
        ("development", admissions.hospital.ne(1)),
        ("Kameda", admissions.hospital.eq(1)),
    ]:
        part = admissions.loc[keep].reset_index(drop=True)
        table = associations(part, ~part.delayed)
        table.insert(0, "cohort", name)
        tables.append(table)
    save(pd.concat(tables, ignore_index=True), "site_check.csv", args.write)

    discharge = (
        admissions.discharge.eq(1)
        & admissions.death.eq(0)
        & admissions.hospitalization.le(7)
    )
    outcomes = []
    for name, outcome in [("live_discharge7", discharge), ("death", admissions.death)]:
        estimates = associations(admissions, outcome)
        estimates.insert(0, "outcome", name)
        outcomes.append(estimates)
    save(pd.concat(outcomes, ignore_index=True), "later_outcomes.csv", args.write)

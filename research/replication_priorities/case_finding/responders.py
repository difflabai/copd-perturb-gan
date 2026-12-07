"""Enumerate COPD SGRQ response differences compatible with published margins."""

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from clinical_events.evaluate import read, rendered, table


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    write = cli.parse_args().write
    rows = {r["diagnosis"]: r for r in read(HERE / "sgrq_margins.csv")}
    columns = ("specialist_paired", "primary_paired", "responders")
    asthma_specialist_n, asthma_primary_n, asthma_total = (
        int(rows["asthma"][column]) for column in columns
    )
    copd_specialist_n, copd_primary_n, copd_total = (
        int(rows["COPD"][column]) for column in columns
    )
    specialist_n = asthma_specialist_n + copd_specialist_n
    primary_n = asthma_primary_n + copd_primary_n
    compatible = []
    for asthma_specialist in range(
        max(0, asthma_total - asthma_primary_n),
        min(asthma_specialist_n, asthma_total) + 1,
    ):
        asthma_primary = asthma_total - asthma_specialist
        for copd_specialist in range(
            max(0, copd_total - copd_primary_n), min(copd_specialist_n, copd_total) + 1
        ):
            copd_primary = copd_total - copd_specialist
            specialist = asthma_specialist + copd_specialist
            primary = asthma_primary + copd_primary
            # The published mixed-diagnosis rates are rounded to whole percentages.
            if (
                2 * abs(100 * specialist - 64 * specialist_n) <= specialist_n
                and 2 * abs(100 * primary - 56 * primary_n) <= primary_n
            ):
                compatible.append(
                    (
                        copd_specialist / copd_specialist_n
                        - copd_primary / copd_primary_n,
                        asthma_specialist,
                        asthma_primary,
                        copd_specialist,
                        copd_primary,
                    )
                )
    if not compatible:
        raise ValueError("Inconsistent published responder margins")
    result = []
    for label, (difference, *cells) in (
        ("minimum", min(compatible)),
        ("maximum", max(compatible)),
    ):
        result.append([label, len(compatible), *cells, *rendered([difference])])
    table(
        HERE / "possible_responses.csv",
        [
            "bound",
            "number_of_tables",
            "asthma_specialist",
            "asthma_primary",
            "COPD_specialist",
            "COPD_primary",
            "COPD_difference",
        ],
        result,
        write,
    )


if __name__ == "__main__":
    main()

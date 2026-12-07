"""Reconstruct paired screening and baseline eosinophil classifications in SUNSET."""

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from clinical_events.evaluate import read, table
from daily_function.evaluate import interval
from regimen_decisions.evaluate import fmt


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    write = cli.parse_args().write
    rows = read(HERE / "exacerbations.csv")
    counts = []
    for measure in ("withdraw_n", "continue_n"):
        n = {row["group"]: int(row[measure]) for row in rows}
        both_low, both_high = n["both below 300"], n["both at least 300"]
        new_high = n["baseline at least 300"] - both_high
        new_low = n["baseline below 300"] - both_low
        if new_low + new_high != n["crossed 300"] or min(new_low, new_high) < 0:
            raise ValueError(
                "The paired groups must reconcile with the baseline groups"
            )
        counts.append([both_low, new_high, new_low, both_high])
    total = [sum(pair) for pair in zip(*counts, strict=True)]
    table(
        HERE / "paired_measurements.csv",
        ["arm", "low_both", "low_to_high", "high_to_low", "high_both"],
        [
            [arm, *values]
            for arm, values in zip(
                ("withdraw", "continue", "all"), [*counts, total], strict=True
            )
        ],
        write,
    )
    _, rise, fall, high = total
    fractions = [
        ("crossed threshold", rise + fall, sum(total)),
        ("baseline high given screening high", high, high + fall),
        ("screening high given baseline high", high, high + rise),
    ]
    table(
        HERE / "repeatability.csv",
        ["group", "events", "total", "proportion", "lower95", "upper95"],
        [
            [label, k, n, fmt(k / n), *map(fmt, interval(k / n, n))]
            for label, k, n in fractions
        ],
        write,
    )


if __name__ == "__main__":
    main()

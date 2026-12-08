"""Compare discharge review at the observed size of the high PEARL band."""

import argparse
import math
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from clinical_events.evaluate import read, table
from regimen_decisions.evaluate import fmt


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    write = cli.parse_args().write
    methods = defaultdict(list)
    for row in read(HERE / "predictions.csv"):
        methods[row["method"]].append(row)
    reference = {r["profile"]: float(r["forecast"]) for r in methods["matched counts"]}
    capacity = sum(
        int(r["n"]) for r in methods["matched counts"] if r["profile"] == "high"
    )
    results = []
    for method, rows in methods.items():
        scores = defaultdict(lambda: [0, 0])
        loss_difference = loss_squared = 0.0
        for row in rows:
            p = float(row["forecast"])
            q = reference[row["profile"]]
            e, n = int(row["events"]), int(row["n"])
            scores[p][0] += e
            scores[p][1] += n
            for y, count in ((0, n - e), (1, e)):
                delta = (p - y) ** 2 - (q - y) ** 2
                loss_difference += count * delta
                loss_squared += count * delta**2
        n = sum(size for _, size in scores.values())
        cases = sum(events for events, _ in scores.values())
        remaining = capacity
        selected = 0.0
        for risk in sorted(scores, reverse=True):
            events, size = scores[risk]
            used = min(remaining, size)
            selected += used * events / size
            remaining -= used
        delta = loss_difference / n
        se = math.sqrt(max(0, loss_squared - n * delta**2) / (n * (n - 1)))
        results.append(
            [
                method,
                n,
                capacity,
                fmt(selected),
                fmt(selected / cases),
                fmt(delta),
                fmt(delta - 1.96 * se),
                fmt(delta + 1.96 * se),
            ]
        )
    table(
        HERE / "reviews.csv",
        [
            "method",
            "n",
            "places",
            "expected_cases",
            "share_of_cases",
            "brier_difference_vs_band_counts",
            "normal_lower95",
            "normal_upper95",
        ],
        results,
        write,
    )


if __name__ == "__main__":
    main()

"""Evaluate frozen source forecasts in an independent rehabilitation trial."""

import argparse
import hashlib
import io
import math
import sys
from collections import defaultdict
from pathlib import Path
from urllib.request import Request, urlopen

from openpyxl import load_workbook
from scipy.stats import binomtest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from clinical_events.evaluate import read, table
from inspiratory_training import cohort as trial

EXPECTED = 32


def records(book):
    for identifier, arm, row in trial.participants(book):
        start, end = row["6MWT pre"], row["6MWT post"]
        if min(start, end) <= 0:
            raise ValueError("Invalid walk distance")
        yield (
            identifier,
            arm,
            -start,
            int(start < 350),
            int(end < 350),
            int(end - start < 30),
        )


def expected_at_capacity(scored, slots):
    """Expected number of assessed shortfalls and unassessed people with uniform ties."""
    remaining = slots
    reached, unknown = 0.0, 0.0
    by_score = defaultdict(list)
    for score, outcome in scored:
        by_score[score].append(outcome)
    for score in sorted(by_score, reverse=True):
        group = by_score[score]
        selected = min(remaining, len(group))
        reached += selected * sum(y == 1 for y in group) / len(group)
        unknown += selected * sum(y is None for y in group) / len(group)
        remaining -= selected
        if not remaining:
            break
    if remaining:
        raise ValueError("Review capacity exceeds cohort size")
    return reached, unknown


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--source", type=Path, help="Local copy of the target workbook")
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    if args.source:
        raw = args.source.read_bytes()
    else:
        req = Request(trial.URL, headers={"User-Agent": "difflab-reproduction/1"})
        with urlopen(req, timeout=90) as response:
            raw = response.read()
    if hashlib.sha256(raw).hexdigest() != trial.SHA256:
        raise ValueError("Target workbook checksum differs")
    book = load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
    try:
        people = list(records(book))
    finally:
        book.close()
    if len(people) != EXPECTED or len({r[0] for r in people}) != EXPECTED:
        raise ValueError("Unexpected target participant inventory")
    eligible = [
        (numeric, profile, y)
        for _, _, numeric, profile, y, _ in people
        if profile is not None
    ]
    n = len(eligible)
    slots = math.ceil(n / 3)
    assessed = sum(y is not None for _, _, y in eligible)
    groups, arms = [], []
    for profile in (0, 1, None):
        members = [r for r in people if r[3] == profile]
        ys = [r[4] for r in members if r[4] is not None]
        interval = binomtest(sum(ys), len(ys)).proportion_ci() if ys else None
        groups.append(
            [
                profile if profile is not None else "unavailable",
                len(members),
                len(ys),
                sum(ys),
                f"{interval.low:.6f}" if interval else "",
                f"{interval.high:.6f}" if interval else "",
            ]
        )
    for arm in sorted({r[1] for r in people}):
        members = [r for r in people if r[1] == arm]
        arms.append(
            [
                arm,
                len(members),
                sum(r[4] is not None for r in members),
                sum(r[4] == 1 for r in members),
            ]
        )
    table(
        HERE / "target_groups.csv",
        ["profile", "records", "assessed", "shortfalls", "risk_low95", "risk_high95"],
        groups,
        args.write,
    )
    table(
        HERE / "target_arms.csv",
        ["arm", "records", "assessed", "shortfalls"],
        arms,
        args.write,
    )
    forecasts = defaultdict(dict)
    for row in read(HERE / "forecasts.csv"):
        forecasts[row["method"]][int(row["profile"])] = float(row["probability"])
    comparisons = []
    ranking = {"numeric checkpoint": [(v, y) for v, _, y in eligible]}
    reference = forecasts["source group rate"]
    for name, pred in forecasts.items():
        observed = sum((pred[i] - y) ** 2 for _, i, y in eligible if y is not None)
        observed_ref = sum(
            (reference[i] - y) ** 2 for _, i, y in eligible if y is not None
        )
        # Sharp bounds on the paired Brier difference for unknown target outcomes.
        low = high = observed - observed_ref
        for _, i, y in eligible:
            if y is None:
                diffs = [
                    (pred[i] - label) ** 2 - (reference[i] - label) ** 2
                    for label in (0, 1)
                ]
                low += min(diffs)
                high += max(diffs)
        comparisons.append(
            [
                name,
                assessed,
                f"{observed / assessed:.8f}",
                f"{(observed - observed_ref) / assessed:.8f}",
                f"{low / n:.8f}",
                f"{high / n:.8f}",
            ]
        )
        ranking[name] = [(pred[i], y) for _, i, y in eligible]
    table(
        HERE / "scores.csv",
        [
            "method",
            "assessed",
            "brier",
            "difference_from_group_rate",
            "all_eligible_difference_low",
            "all_eligible_difference_high",
        ],
        comparisons,
        args.write,
    )
    reviews = []
    for name, scored in ranking.items():
        reached, unknown = expected_at_capacity(scored, slots)
        reviews.append(
            [
                name,
                n,
                slots,
                f"{reached:.6f}",
                f"{unknown:.6f}",
                f"{(reached + unknown):.6f}",
            ]
        )
    table(
        HERE / "review.csv",
        [
            "method",
            "eligible",
            "slots",
            "documented_reached",
            "unknown_selected",
            "maximum_reached",
        ],
        reviews,
        args.write,
    )
    table(
        HERE / "walking_gain.csv",
        ["profile", "assessed", "gain_below_30m"],
        [
            [p, sum(r[3] == p for r in people), sum(r[5] for r in people if r[3] == p)]
            for p in (0, 1)
        ],
        args.write,
    )


if __name__ == "__main__":
    main()

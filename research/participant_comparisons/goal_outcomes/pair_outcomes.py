"""Pair the goal with the original arm, fold and score, releasing only counts."""

import argparse
import csv
import io
import json
import sys
from collections import Counter
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from extract import TRIAL, assigned_rows, extract


def outcomes(payload):
    from openpyxl import load_workbook

    rows = iter(
        load_workbook(io.BytesIO(payload), read_only=True, data_only=True).active.values
    )
    header = next(rows)
    for values in rows:
        record = dict(zip(header, values, strict=True))
        if record["Group_allocation"] not in (TRIAL["active"], TRIAL["control"]):
            continue
        vital = record["Alive_at_12months"]
        events = record[
            "Number_serious_AECOPD_events_in_12mnth_following_index_admission"
        ]
        withdrawn = record["Withdraw_from_study"]
        if (
            vital not in ("Yes", "No")
            or withdrawn not in ("Yes", "No")
            or type(events) is not int
            or events < 0
        ):
            raise ValueError("Invalid vital status, withdrawal, or severe event count")
        goal = int(vital == "Yes" and events == 0)
        yield record["Participant_ID"], goal, bool(goal and withdrawn == "Yes"), events


def native_counts(values):
    return {
        "assessed": len(values),
        "with_any_severe_exacerbation": sum(v >= 1 for v in values),
        "with_repeated_severe_exacerbations": sum(v >= 2 for v in values),
        "total_severe_exacerbations": sum(values),
    }


def aggregate(payload):
    if extract(payload) != (ROOT.parent / "cohort.csv").read_text():
        raise ValueError(
            "The source no longer reproduces the original validation folds"
        )
    goals = {
        identity: (goal, uncertain, native)
        for identity, goal, uncertain, native in outcomes(payload)
    }
    counts = Counter()
    values = [[], []]
    for identity, fold, arm, status, low, high in assigned_rows(payload):
        goal, uncertain, native = (
            goals.pop(identity) if identity is not None else (-1, False, None)
        )
        if native is not None:
            values[arm].append(native)
        counts[fold, arm, status, low, high, goal, int(uncertain)] += 1
    if goals:
        raise ValueError("Unmatched goal outcomes")
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(
        ["fold", "arm", "status", "low", "high", "goal", "uncertain_success", "count"]
    )
    writer.writerows([*keys, count] for keys, count in sorted(counts.items()))
    return {
        "paired_counts.csv": output.getvalue(),
        "native_counts.json": json.dumps(
            {
                label: native_counts(v)
                for label, v in zip(("control", "intervention"), values, strict=True)
            },
            indent=2,
        )
        + "\n",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.source:
        payload = args.source.read_bytes()
    else:
        response = requests.get(TRIAL["url"], timeout=90)
        response.raise_for_status()
        payload = response.content
    for filename, content in aggregate(payload).items():
        path = ROOT / filename
        if args.write:
            path.write_text(content)
        elif path.read_text() != content:
            raise ValueError(f"Goal counts differ from {filename}")

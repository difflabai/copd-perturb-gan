"""Describe the proposal population and the choice already made on selection families."""

import argparse
import csv
import gzip
import io
import json
import os
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RULES = ("Game settings within assay", "Fresh uniform", "Gaussian")


def rows(path):
    reader = gzip.open if path.suffix == ".gz" else open
    with reader(path, "rt", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def index_by(table, key):
    by_id = {row[key]: row for row in table}
    if len(by_id) != len(table):
        raise ValueError("Repeated identifier")
    return by_id


def top(selection):
    def score(row):
        return tuple(int(row[k]) for k in ("net", "hits", "running_total"))

    best = max(map(score, selection.values()))
    return sorted(int(k) for k, v in selection.items() if score(v) == best)


def summarize(root, study):
    pool = rows(root / "nominations.csv.gz")
    hist = rows(root / "history.csv.gz")
    results = rows(root / "proposals.csv.gz")
    test = index_by(rows(root.parent / "measured.csv"), "id")
    original = json.loads(
        (root.parents[2] / "rounds/2026-12-13-within/picks.json").read_text()
    )
    for seed, suffix in [(22, ""), (251, " (251)")]:
        for method in RULES:
            name = method + suffix

            def take(records, label=name):
                data = index_by([v for v in records if v["method"] == label], "index")
                if set(data) != set(map(str, range(24))):
                    raise ValueError("Incomplete proposal population")
                return data

            predicted = take(pool)
            measured = take(results)
            sel = take([v for v in hist if v["stage"] == "selection"])
            if any(int(v["seed"]) != seed for v in sel.values()):
                raise ValueError("Wrong selection population")
            # Verify the historical winner using only the original selection scores.
            tied = top(sel)
            chosen = str(tied[0])
            counts = Counter()
            n_hit = 0
            for i, row in predicted.items():
                ids = [row[f"slot_{k}"] for k in range(1, 6)]
                if len(set(ids)) != 5:
                    raise ValueError("Duplicate slots")
                if i == chosen and ids != original[name]:
                    raise ValueError("Historical selection changed")
                if (row["chosen"] == "True") != (i == chosen):
                    raise ValueError("Selection flag")
                hits = [k for k in ids if test[k]["outcome"] == "pass"]
                counts.update(hits)
                n_hit += bool(hits)
                expected = (
                    len(hits),
                    sum(test[k]["warning"] == "True" for k in ids),
                    sum(test[k]["outcome"] == "unknown" for k in ids),
                )
                if expected != tuple(
                    int(measured[i][k]) for k in ("hits", "warnings", "unknown")
                ):
                    raise ValueError("Disagreement with measured outcomes")
            yield {
                "study": study,
                "seed": seed,
                "method": method,
                "proposals": len(predicted),
                "lists_with_hit": n_hit,
                "total_hit_slots": sum(counts.values()),
                "total_warning_slots": sum(
                    int(v["warnings"]) for v in measured.values()
                ),
                "total_unknown_slots": sum(
                    int(v["unknown"]) for v in measured.values()
                ),
                "unique_hits": len(counts),
                "hit_families": len({test[k]["group"] for k in counts}),
                "top_ties": len(tied),
                "chosen_index": chosen,
                "chosen_hits": measured[chosen]["hits"],
                "chosen_warnings": measured[chosen]["warnings"],
                "hit_occurrences": json.dumps(
                    dict(sorted(counts.items())), ensure_ascii=False
                ),
            }


def run(write):
    report = []
    for key, name in [("LUNG", "Airway"), ("BONE", "Bone"), ("NEURON", "Neuron-glia")]:
        src = Path(os.environ[key]) / "research/treatment/feedback/within"
        report.extend(summarize(src, name))
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=list(report[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(report)
    path = ROOT / "proposal_summary.csv"
    if write:
        path.write_text(stream.getvalue())
    if path.read_text() != stream.getvalue():
        raise ValueError("Summary mismatch")
    print(
        "Checked",
        len(report),
        "populations and",
        sum(r["proposals"] for r in report),
        "lists",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    run(parser.parse_args().write)

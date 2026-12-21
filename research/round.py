"""Retrospective, cross-line RNA ranking comparison in smoking-related COPD."""

import csv

AS_OF = "21 December 2026"
PROJECT = "copd-perturb-gan"
NAME = "COPD"
COUNT = "355"
COUNT_LABEL = "marketed drugs screened"
POOL = "55 drugs with measured RNA in both lung cell lines"
ENDPOINT = "Positive HCC515 RNA cosine against both smoking-exposed cohort contrasts"
LEGACY_REPORT = "screen.html"
EVALUATION = "Retrospective cross-line RNA comparison on previously published data."
SOURCE = "results/expanded/screen_ranks.csv"


def evaluate(root):
    with (root / SOURCE).open(newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["measured_lines"] == "2"]

    def weaker(row, line):
        return min(
            float(row[f"measured_{line}_{cohort}"])
            for cohort in ("primary", "GSE171541")
        )

    def top_five(key):
        return [r["drug"] for r in sorted(rows, key=lambda r: (-key(r), r["drug"]))[:5]]

    picks = {
        "Measured A549 response": top_five(lambda r: weaker(r, "A549")),
        "Predicted AT2 response": top_five(lambda r: float(r["worst_human"])),
    }
    outcomes = {r["drug"]: weaker(r, "HCC515") > 0 for r in rows}
    return picks, outcomes

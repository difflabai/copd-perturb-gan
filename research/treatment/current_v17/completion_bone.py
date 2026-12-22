"""Reconcile paired spine films with the EUROSCOP cohort. Report missingness explicitly."""

import argparse
from fractions import Fraction
from math import ceil

from completion_data import OUT, interval, save
from outside_search import STUDY

# Original reports and cohort links are in INHALER_TRIALS.md.
ORIGINAL = ((634, 458, 322, 43, 5), (643, 454, 331, 38, 3))


def check_counts(row):
    total, completed, films, old, new = row
    if (
        not 0 <= max(old, new) <= films <= completed <= total
        or min(old, new) < 0
        or films == 0
    ):
        raise ValueError("Check the study populations")
    return total - films


def boundary(a, b):
    ma, mb = map(check_counts, (a, b))
    na, nb = a[0], b[0]
    # For each possible count of new cases among those without films in arm A,
    # find the first integer in B that makes its proportion at least as high.
    records = []
    for i in range(ma + 1):
        j = max(0, ceil(Fraction((a[4] + i) * nb, na)) - b[4])
        records.append(
            {
                "unseen_with": i,
                "unseen_without_to_reverse": j if j <= mb else "",
                "missing_with": ma,
                "missing_without": mb,
                "preceding_difference": 100 * ((a[4] + i) / na - (b[4] + j - 1) / nb)
                if 0 < j <= mb + 1
                else "",
                "difference": 100 * ((a[4] + i) / na - (b[4] + j) / nb)
                if j <= mb
                else "",
            }
        )
    return records


def run(check):
    if STUDY not in ("osteo", "copd"):
        raise ValueError("Unexpected project")
    a, b = ORIGINAL
    rows = boundary(a, b)
    summary = []
    for name, v in zip(("Budesonide", "Placebo"), ORIGINAL, strict=True):
        n, c, x, old, new = v
        summary.append(
            {
                "arm": name,
                "randomized": n,
                "finished": c,
                "paired_films": x,
                "prior_fractures": old,
                "people_with_new_fractures": new,
                "missing": n - x,
                "left": n - c,
                "finished_without_pair": c - x,
                "coverage": 100 * x / n,
                "risk": 100 * new / x,
            }
        )
    save(OUT / "euroscop.csv", summary, check)
    save(OUT / "tipping.csv", rows, check)
    estimates = []
    for label, events in (
        ("paired films only", (a[4], b[4], a[2], b[2])),
        ("assume none in either unobserved group", (a[4], b[4], a[0], b[0])),
        ("assume none with drug and three without", (a[4], b[4] + 3, a[0], b[0])),
        ("extreme low", (a[4], b[4] + check_counts(b), a[0], b[0])),
        ("extreme high", (a[4] + check_counts(a), b[4], a[0], b[0])),
    ):
        delta, lo, hi = interval(*events)
        observed = label == "paired films only"
        estimates.append(
            {
                "analysis": label,
                "with_events": events[0],
                "without_events": events[1],
                "with_n": events[2],
                "without_n": events[3],
                "difference": delta,
                "lower": lo if observed else "",
                "upper": hi if observed else "",
            }
        )
    save(OUT / "scenarios.csv", estimates, check)
    print("First reversal", rows[0]["unseen_without_to_reverse"], "cases")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    run(p.parse_args().check)

"""Use the opposite Sanger cell lines and unchanged original family folds."""

import argparse
from unittest.mock import patch

import comparable_cells as cells
import comparable_data as data
import comparable_inputs as ci
import comparable_search as search


def location(half):
    if half not in cells.HALF:
        raise ValueError("Unknown half")
    return cells.DIR / half


def prepare(half):
    other = cells.source(half)
    with patch.object(data, "inputs", return_value=other):
        return ci.setup("disjoint")


def source(half):
    prepared = prepare(half)
    with patch.object(ci, "setup", return_value=prepared):
        return ci.source(location(half), 100)


def inputs(half, check):
    panel = location(half)
    table, n = prepare(half)
    vals, facts = ci.components(table, n, "disjoint", 100)
    facts["panel"] = half
    data.save(panel / "inputs_100.csv.gz", vals, check)
    data.save(panel / "coverage.csv", facts, check)
    data.save(
        panel / "folds.csv",
        table[["key", "family", "role", "order", "cv"]].drop_duplicates("key"),
        check,
    )
    rows, _ = source(half)
    print(
        "Target", half, "rows", len(rows), "families", rows.family.nunique(), flush=True
    )


def jobs():
    if not search.control(True, False):
        raise ValueError("Control failed")
    for h in cells.HALF:
        for form in search.FORMS:
            for s in search.SEEDS:
                yield h, form, s


def run(h, form, seed, check):
    training = source(h)
    with patch.object(ci, "source", return_value=training):
        search.run((location(h), 100, form, seed), check)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    m = p.add_mutually_exclusive_group(required=True)
    m.add_argument("--prepare", action="store_true")
    m.add_argument("--worker", type=int, nargs=2, metavar=("INDEX", "COUNT"))
    p.add_argument("--check", action="store_true")
    o = p.parse_args()
    search.worked()
    if o.prepare:
        for h in cells.HALF:
            inputs(h, o.check)
    else:
        i, n = o.worker
        if not 0 <= i < n:
            raise ValueError("Worker index")
        for x in list(jobs())[i::n]:
            run(*x, o.check)

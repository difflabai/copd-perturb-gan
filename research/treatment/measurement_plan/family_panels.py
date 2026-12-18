"""Match missing tests to panels of other compounds, using metadata alone."""

import argparse
import hashlib
from itertools import combinations

import pandas as pd

from common import PINS, load, publish
from coverage_inputs import CELLS, GROUP
from coverage_scores import PENDING
from extend_inputs import ALL
from extend_inputs import OUT as BASE
from family_inputs import LEVEL, OUT
from gemma_features import references

MINIMUM = 30
RATIO = 1.002
EXACT = "exact"
CLOSE = "nearby"


def grids(t):
    """Map amount to eligible lines for each single parent."""
    if t.duplicated(GROUP).any() or t.plates.lt(2).any():
        raise ValueError("Duplicate or unreplicated line")
    groups = t.groupby(LEVEL).line.agg(lambda a: frozenset(a))
    lookup = {}
    for (k, p), g in groups.items():
        lookup.setdefault(k, {})[p] = g
    return lookup


def ratio(a, b):
    return max(a / b, b / a)


def matched(available, low, high, scale):
    options = {}
    for key, grid in available.items():
        lower = [x for x in grid if ratio(x, low) <= scale]
        upper = [x for x in grid if ratio(x, high) <= scale]
        for l in lower:
            for h in upper:
                if l * 2 <= h and (scale == 1 or (l, h) != (low, high)):
                    other = grid[l] & grid[h]
                    options.setdefault((l, h), {})[key] = other
    return options


def triple(families, groups, cells):
    """Maximize distinct families first. Select by code only after fixing the triple."""
    candidates = {}
    for key, available in sorted(groups.items()):
        for panel in combinations(sorted(available & cells), 3):
            candidates.setdefault(panel, {}).setdefault(families[key], key)
    if not candidates:
        return (), {}
    best = min(candidates, key=lambda panel: (-len(candidates[panel]), panel))
    return best, candidates[best]


def choose(row, known, families, available, cells):
    low, high = row.low, row.high
    if len(cells) != row.n or not (low > 0 and high >= 2 * low):
        raise ValueError("Incomplete prior pair")
    exact = matched(available, low, high, 1).get((low, high), {})
    before = matched(known, low, high, 1).get((low, high), {})
    _, earlier = triple(families, before, cells)
    a, b = triple(families, exact, cells)

    def n(v):
        return len({families[k] for k in v})

    def broad(v):
        return n(k for k, t in v.items() if len(t) >= 3)

    stats = {
        "previous_both": broad(before),
        "previous_fixed": len(earlier),
        "both": n(exact),
        "three_lines": broad(exact),
        "three_shared": n(k for k, t in exact.items() if len(t & cells) >= 3),
        "fixed_three": len(b),
        "all_query_lines": n(k for k, t in exact.items() if cells <= t),
    }
    if not (
        stats["previous_both"] <= stats["three_lines"] <= stats["both"]
        and stats["previous_fixed"]
        <= stats["fixed_three"]
        <= stats["three_shared"]
        <= stats["three_lines"]
        and (len(cells) < 3 or stats["all_query_lines"] <= stats["fixed_three"])
    ):
        raise ValueError("Invalid coverage")
    category = EXACT
    factor, l, h = 1.0, low, high
    near = 0
    if len(b) < MINIMUM:
        options = []
        for (u, v), g in matched(available, low, high, RATIO).items():
            selected, parents = triple(families, g, cells)
            if parents:
                options.append(
                    (
                        -len(parents),
                        max(ratio(u, low), ratio(v, high)),
                        u,
                        v,
                        selected,
                        parents,
                    )
                )
        if options:
            best = min(options, key=lambda o: o[:-1])
            near = -best[0]
            if near >= MINIMUM:
                _, factor, l, h, a, b = best
                category = CLOSE
    stats["nearby_families"] = near if stats["fixed_three"] < MINIMUM else None
    if len(b) < MINIMUM:
        return stats, {}, {}
    value = "|".join([row.disease, str(l), str(h), *a])
    panel = hashlib.sha256(value.encode()).hexdigest()[:16]
    return (
        stats,
        {
            "group": category,
            "panel": panel,
            "tested_low": l,
            "tested_high": h,
            "ratio": factor,
            "cells": "|".join(a),
            "families": len(b),
        },
        b,
    )


def run(d, check):
    design = load(OUT / "design.csv")
    t = design[design.disease.eq(d)]
    samples = load(OUT / "reference_samples.csv")
    samples = samples[samples.disease.eq(d)]
    fresh = samples.groupby(GROUP).rna_plate.nunique().rename("plates").reset_index()
    n = fresh.groupby(LEVEL).size().rename("actual")
    q = t.join(n, on=LEVEL, validate="1:1")
    if not q.actual.eq(q.n).all() or len(fresh) != t.n.sum():
        raise ValueError("Changed line counts")
    from gemma_inputs import DEV

    old = references(d)
    query = old[old.comparison.eq(PENDING)]
    more = load(BASE / d / "lines.csv")
    prev = pd.concat([old[old.comparison.eq(DEV)], more], ignore_index=True)
    if CELLS[d] in set(fresh.line) or (d == "alz" and fresh.line.eq("NEU").any()):
        raise ValueError("Target in features")
    available = grids(fresh)
    known = grids(prev)
    inputs = grids(query)
    if any(
        not lines <= available[k][p] for k, g in known.items() for p, lines in g.items()
    ):
        raise ValueError("Lost earlier cells")
    keys = (
        t[["key", "family", "name", "fold"]]
        .drop_duplicates()
        .set_index("key", verify_integrity=True)
    )
    fam = keys.family.to_dict()
    folds = keys.fold.to_dict()
    cases = load(BASE / d / "pending.csv")
    fields = [
        "disease",
        "key",
        "name",
        "family",
        "low",
        "high",
        "n",
        "free_peak",
        "new",
        "direct_open",
        "warning",
        "under_peak",
        "matched_families",
    ]
    cases = cases[cases.training.eq(ALL)][fields]
    if (
        not cases.key.is_unique
        or set(inputs) != set(cases.key)
        or set(cases.family) & set(fam.values())
    ):
        raise ValueError("Query overlap")
    panels = {}
    rows = []
    for r in cases.itertuples(index=False):
        if (
            set(inputs[r.key]) != {r.low, r.high}
            or inputs[r.key][r.low] != inputs[r.key][r.high]
        ):
            raise ValueError("Different cells")
        stats, info, picks = choose(r, known, fam, available, inputs[r.key][r.low])
        rows.append({**r._asdict(), **stats, **info})
        if not picks:
            continue
        pid = info["panel"]
        new = [
            {
                "panel": pid,
                "key": k,
                "family": f,
                "fold": folds[k],
                "low": info["tested_low"],
                "high": info["tested_high"],
                "cells": info["cells"],
            }
            for f, k in sorted(picks.items())
        ]
        if panels.setdefault(pid, new) != new:
            raise ValueError("Ambiguous panel")
    index = pd.DataFrame(rows)
    members = pd.DataFrame([r for _, p in sorted(panels.items()) for r in p])
    if (
        members.duplicated(["panel", "family"]).any()
        or members.groupby("family").fold.nunique().max() != 1
        or members.groupby("panel").family.nunique().lt(MINIMUM).any()
        or set(members.panel) != set(index.panel.dropna())
    ):
        raise ValueError("Incomplete panels")
    for name, table in [("questions", index), ("members", members)]:
        publish(OUT / d / (name + ".csv"), table, check)
    print(
        d,
        len(index),
        index.three_lines.ge(30).sum(),
        len(panels),
        len(members),
        members.family.nunique(),
        members.key.nunique(),
        index.groupby("group").direct_open.agg(["size", "sum"]).to_dict(),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    for d in PINS:
        run(d, args.check)

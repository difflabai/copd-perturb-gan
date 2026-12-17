"""Exact bounds for hit counts. No unknown response is used as a measurement."""

from collections import Counter
from itertools import product
from math import comb

import numpy as np
import pandas as pd

from common import BUDGET, HEAD, HERE, KEYS, MODELS, PINS, SEEDS, load, publish
from response import REF
from response_check import check_lock

RULES = SEEDS + REF


def histogram(rows):
    # The five pick totals matter only up to a common offset.
    # Store the other four totals relative to the final reference.
    zero = (0, 0, 0, 0)
    counts = Counter({zero: 1})
    shifts = Counter(tuple(int(i - r[-1]) for i in r[:-1]) for r in rows)
    for shift, n in shifts.items():
        new = Counter()
        for hit in range(n + 1):
            delta = [hit * j for j in shift]
            ways = comb(n, hit)
            for v, mass in counts.items():
                new[tuple(a + b for a, b in zip(v, delta, strict=True))] += mass * ways
        counts = new
    if sum(counts.values()) != 2 ** len(rows):
        raise ValueError("Missing outcomes")
    return counts


def margin(v):
    return min(v[:2]) - max(0, *v[2:])


def feasible(rows):
    counts = histogram(rows)
    out = Counter()
    for totals, n in counts.items():
        out[margin(totals)] += n
    return out


def audit(rows):
    """Second calculation. Two halves enumerated independently, then compare all score differences."""
    n = len(rows)

    def side(block):
        v = np.asarray(list(product([0, 1], repeat=len(block))), dtype=int)
        totals = v @ block
        delta = (totals[:, :2, None] - totals[:, None, 2:]).reshape(len(v), 6)
        return np.unique(delta, axis=0, return_counts=True)

    a, ac = side(rows[: n // 2])
    b, bc = side(rows[n // 2 :])
    out = Counter()
    for i, v in enumerate(a):
        result = (b + v).min(axis=1)
        for key in np.unique(result):
            out[int(key)] += int(ac[i]) * int(bc[result == key].sum())
    return out


def force(rows):
    """How many outcomes reach the margin if each particular result is a miss?"""
    old = {}
    result = []
    for i, r in enumerate(rows):
        key = tuple(r)
        if key not in old:
            table = histogram(np.delete(rows, i, axis=0))
            miss, hit = 0, 0
            for c, v in table.items():
                miss += v * (margin(c) >= 2)
                hit += v * (
                    margin(
                        tuple(
                            int(s + t - r[-1]) for s, t in zip(c, r[:-1], strict=True)
                        )
                    )
                    >= 2
                )
            old[key] = (miss, hit)
        result.append(old[key])
    return result


def summarize(d, version, t):
    counts = []
    diff = []
    methods = []
    picks = t[[HEAD + model for model in RULES]].le(BUDGET).to_numpy(dtype=np.int16)
    if not (picks.sum(axis=0) == BUDGET).all() or len(t) < 10 or not t.key.is_unique:
        raise ValueError("Invalid shortlists")
    conflict = np.ptp(picks, axis=1) > 0
    if version == "original" and not np.array_equal(conflict, t.pg_difference):
        raise ValueError("Original choices changed")
    warnings = picks[t.warning.astype(bool)].sum(axis=0)
    rates = warnings[:2].max() <= warnings[2:].min()
    for method, col in zip(RULES, picks.T, strict=True):
        items = t[col.astype(bool)]
        methods.append(
            {
                "disease": d,
                "version": version,
                "model": method,
                "picks": len(items),
                "families": items.family.nunique(),
                "maximum_if_kept": int(items.direct_open.sum()),
                "clear_nearby": int(items.under_peak.sum()),
                "warnings": int(items.warning.sum()),
                "confirmed_hits": 0,
                "unresolved_records": len(items),
            }
        )
    for state, keep in [
        ("fixed", t.direct_open.to_numpy(dtype=bool)),
        ("repeats", ~t.all_miss.to_numpy(dtype=bool)),
        ("fresh", np.ones(len(t), dtype=bool)),
    ]:
        ids = conflict & keep
        rows = picks[ids]
        stats = feasible(rows)
        if stats != audit(rows):
            raise ValueError("Margin cross-check")
        valid = sum(v for k, v in stats.items() if k >= 2)
        fixed = force(rows) if valid else [(0, 0)] * len(rows)
        missing = []
        required = []
        for r, (no, yes) in zip(t[ids].itertuples(), fixed, strict=True):
            if yes + no != valid:
                raise ValueError("Forcing counts")
            condition = "no assignment"
            if valid:
                if no == 0:
                    required.append(r.name)
                    condition = "must pass"
                elif yes == 0:
                    missing.append(r.name)
                    condition = "must miss"
                else:
                    condition = "either"
            diff.append(
                {
                    "disease": d,
                    "version": version,
                    "state": state,
                    "key": r.key,
                    "name": r.name,
                    "family": r.family,
                    "low_uM": r.low,
                    "high_uM": r.high,
                    "assignments_if_miss": no,
                    "assignments_if_pass": yes,
                    "condition": condition,
                    "warning": r.warning,
                    "nearby_growth": r.under_peak,
                }
            )
        counts.append(
            {
                "disease": d,
                "version": version,
                "state": state,
                "pool": len(t),
                "families": t.family.nunique(),
                "different": int(conflict.sum()),
                "open": int(ids.sum()),
                "min_margin": min(stats),
                "max_margin": max(stats),
                "combinations": sum(stats.values()),
                "gain_of_two": valid,
                "must_pass": " | ".join(sorted(required)),
                "must_miss": " | ".join(sorted(missing)),
                "max_pg_warnings": int(warnings[:2].max()),
                "min_reference_warnings": int(warnings[2:].min()),
                "warning_rule": bool(rates),
                "family_pool": t.family.nunique() >= 30,
                "clears_known_requirements": bool(
                    rates and valid and t.family.nunique() >= 30
                ),
            }
        )
    return counts, diff, methods, picks


def link(d, old, refit, clinical):
    cols = ["disease", "key", "family", "low", "high", "n"]
    t = old.merge(
        refit, how="outer", on=cols, validate="1:1", suffixes=("", " revised")
    )
    if len(t) != len(old) or not t.key.is_unique or not t.name.notna().all():
        raise ValueError("Missing predictions")
    pieces = clinical[clinical.disease.eq(d)]
    fields = [
        "key",
        "direct_open",
        "pg_difference",
        "all_miss",
        "under_peak",
        "new",
        "warning",
        "planned",
        "same_plan",
        "separate",
        "test_level",
        "observed_signal",
        "min_free",
        "assessment",
        "link",
    ]
    t = t.merge(pieces[fields], on="key", validate="1:1")
    if (
        len(t) != len(old)
        or not t[[HEAD + k + " revised" for k in RULES]].notna().all().all()
    ):
        raise ValueError("Measurement join")
    t = t.sort_values("key", ignore_index=True)
    selections = []
    result = [[], [], []]
    for version, suffix in [("original", ""), ("response", " revised")]:
        z = t.copy()
        for model in MODELS:
            z[HEAD + model] = t[HEAD + model + suffix]
            expected = z.sort_values([model + suffix, "key"], ascending=[False, True])
            if not np.array_equal(expected[HEAD + model], np.arange(1, len(z) + 1)):
                raise ValueError("Incorrect ranks")
        a, b, c, arr = summarize(d, version, z)
        for x, y in zip(result, [a, b, c], strict=True):
            x.extend(y)
        selections.append(arr)
    a, b = selections
    queue = t[cols + ["name", "free_peak", *fields[1:]]].copy()
    for tag, arr in zip(["original", "response"], selections, strict=True):
        queue[tag + "_first"] = (np.ptp(arr, axis=1) > 0) & t.direct_open.astype(bool)
        queue[tag + "_picks"] = [
            " | ".join(k for k, f in zip(RULES, row, strict=True) if f) for row in arr
        ]
    queue["tests_both"] = queue.original_first & queue.response_first
    queue["either_first"] = queue.original_first | queue.response_first
    queue["pg_shift"] = np.any(a[:, :2] != b[:, :2], axis=1) & t.direct_open.astype(
        bool
    )
    queue["same_direction"] = (a == b).all(axis=1) & queue.tests_both
    queue["two_growth"] = queue.under_peak & queue.tests_both
    queue["shared_choices"] = a.all(axis=1) & b.all(axis=1) & t.direct_open.astype(bool)
    if (
        not queue.loc[queue.either_first, "new"].eq(4).all()
        or not queue.loc[queue.pg_shift, "either_first"].all()
    ):
        raise ValueError("Recheck cost")
    for k in RULES:
        for tag, suffix in [("original", ""), ("response", " revised")]:
            queue[tag + " " + k] = t[HEAD + k + suffix]
    return result, queue


def run(check):
    gaps = load(HERE / "gaps.csv")
    decisions, forcing, methods = [], [], []
    comparisons = []
    for d in PINS:
        folder = HERE / d
        check_lock(folder / "response")
        old = load(folder / "predictions.csv")
        fresh = load(folder / "response" / "missing.csv")
        results, q = link(d, old, fresh, gaps)
        for a, b in zip([decisions, forcing, methods], results, strict=True):
            a.extend(b)
        comparisons.append(q)
    joint = pd.concat(comparisons, ignore_index=True)
    table = pd.DataFrame(decisions)
    if joint.duplicated(KEYS).any() or len(joint) != 138:
        raise ValueError("Revisit conclusions")
    for name, data in [
        ("joint", joint),
        ("margins", table),
        ("constraints", pd.DataFrame(forcing)),
        ("shortlist_bounds", pd.DataFrame(methods)),
    ]:
        publish(name + ".csv", data, check)
    print(
        table[table.state.eq("fixed")][
            [
                "disease",
                "version",
                "open",
                "max_margin",
                "gain_of_two",
                "must_pass",
                "must_miss",
            ]
        ].to_string(index=False)
    )
    print(
        joint.groupby("disease")[
            [
                "original_first",
                "response_first",
                "tests_both",
                "either_first",
                "pg_shift",
                "two_growth",
            ]
        ]
        .sum()
        .to_string()
    )


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    run(p.parse_args().check)

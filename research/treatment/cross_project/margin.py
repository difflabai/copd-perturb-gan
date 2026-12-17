"""Exact sensitivity to unknown outcomes, sharing one variable per drug and study."""

from itertools import combinations

from priorities import CASES, LABELS, MAIN, OPEN, index

TESTS = {
    "regression": ("regression",),
    "search": ("search_22", "search_251"),
    "swap": ("swap_22", "swap_251"),
}
UNRESTRICTED = "Original"
REPEATS = "Keep levels with repeated misses fixed"
NEED = 2


def limits(cols, count, allowed=(0, 1)):
    """All possible net gains. Store the shortest evidence for each vector."""
    zero = (0,) * count
    states = {zero: ()}
    for drug, effects in sorted(cols.items()):
        if len(effects) != count or not any(effects):
            raise ValueError("Invalid difference")
        table = {}
        for state, path in states.items():
            for value in allowed:
                add = tuple(min(0, x) if value is None else value * x for x in effects)
                nxt = tuple(a + b for a, b in zip(state, add, strict=True))
                alt = path if value is None else path + ((drug, value),)
                if nxt not in table or (len(alt), alt) < (len(table[nxt]), table[nxt]):
                    table[nxt] = alt
        states = table
    return states


def upper(cols, n):
    return max(map(min, limits(cols, n)))


def force(cols, n, target=NEED):
    """Minimally many results that make a lead inevitable in every run."""
    states = limits(cols, n, (None, 0, 1))
    return min(
        (p for s, p in states.items() if min(s) >= target),
        key=lambda x: (len(x), x),
        default=None,
    )


def opposite(cols):
    return {k: tuple(-v for v in x) for k, x in cols.items()}


def after(cols, failed):
    return {k: v for k, v in cols.items() if k not in failed}


def stops(groups, target=NEED):
    """Smallest all-miss sets that exclude the forward margin in *all* groups."""
    active = [(c, n) for c, n in groups if upper(c, n) >= target]
    keys = sorted({k for c, _ in active for k, v in c.items() if max(v) > 0})
    for length in range(len(keys) + 1):
        best = [
            ks
            for ks in combinations(keys, length)
            if all(upper(after(c, ks), n) < target for c, n in active)
        ]
        if best:
            return best
    raise AssertionError("All misses must suffice")


def grouped(questions, contrasts):
    return {
        name: (
            {
                k: tuple(contrasts[t].get(k, 0) for t in tests)
                for k in sorted({k for t in tests for k in contrasts[t]})
            },
            len(tests),
        )
        for name, tests in questions.items()
    }


def family_floor(signs, family):
    families = {family[k] for k, v in signs.items() if v > 0}
    if "" in families:
        raise ValueError("Missing family")
    return len(families), min(1, 2 ** (1 - len(families)))


def plan(pending, panels):
    profiles = index(panels["borrow-inputs"])
    repeated = index(panels["fixed-pairs"])
    lists = index(panels["borrow-runs"], ("disease", "pool", "method"))
    pending = index(pending)
    margins, per_run, shortlist = [], [], []
    assert len(repeated) == 710
    for disease in LABELS:
        original = {k: v for (d, k), v in pending.items() if d == disease}
        hold = {
            k
            for k, r in original.items()
            if r["decision"] == OPEN
            and int(repeated[disease, k]["Readings to put on hold"]) > 0
        }
        names = {k: r["name"] for k, r in original.items()}

        def describe(keys, names=names):
            return "|".join(sorted(names[k] for k in keys))

        for scenario, deferred in ((UNRESTRICTED, set()), (REPEATS, hold)):
            rows = {k: v for k, v in original.items() if k not in deferred}
            contrasts = {}
            for tag, a, b in CASES:
                l, r = [
                    set(lists[disease, MAIN, j]["drugs"].split("|")) for j in [a, b]
                ]
                signs = {k: 1 if k in l else -1 for k in (l ^ r) & rows.keys()}
                assert signs == {
                    k: (1 if side == "first" else -1)
                    for k, x in rows.items()
                    for item in x["affected_lists"].split("|")
                    for field, side in [item.split("=")]
                    if field == tag
                }
                contrasts[tag] = signs
                nf, floor = family_floor(
                    signs, {k: profiles[disease, k]["family"] for k in signs}
                )
                positives = {k for k, v in signs.items() if v > 0}
                per_run.append(
                    {
                        "disease": disease,
                        "scenario": scenario,
                        "comparison": tag,
                        "first": a,
                        "second": b,
                        "forward_max": len(positives),
                        "reverse_max": len(signs) - len(positives),
                        "forward_families": nf,
                        "best_case_two_sided_p": floor,
                        "forward": describe(positives),
                        "reverse": describe(signs.keys() - positives),
                        "deferred": describe((l ^ r) & deferred),
                    }
                )
            groups = grouped(TESTS, contrasts)
            for test, (cols, n) in groups.items():
                path = force(cols, n)
                stop = stops([(cols, n)])
                best = upper(cols, n)
                assert (path is not None) == (best >= NEED)
                margins.append(
                    {
                        "disease": disease,
                        "scenario": scenario,
                        "comparison": test,
                        "runs": n,
                        "open_drugs": len(cols),
                        "best_in_every_run": best,
                        "best_reverse_in_every_run": upper(opposite(cols), n),
                        "fewest_misses_to_rule_out": len(stop[0]),
                        "all_minimal_miss_sets": " or ".join(describe(j) for j in stop),
                        "minimum_results_to_guarantee": ""
                        if path is None
                        else len(path),
                        "example_required_passes": describe(
                            k for k, v in (path or ()) if v
                        ),
                        "example_required_misses": describe(
                            k for k, v in (path or ()) if not v
                        ),
                    }
                )
            common = stops(groups.values())
            for k, x in sorted(original.items()):
                single_miss = sorted(
                    q
                    for q, (c, n) in groups.items()
                    if upper(c, n) >= NEED and upper(after(c, {k}), n) < NEED
                )
                shortlist.append(
                    {
                        "disease": disease,
                        "scenario": scenario,
                        "name": names[k],
                        "key": k,
                        "missing": x["missing"],
                        "coverage_readings": x["minimum"],
                        "growth_plan": x["support"],
                        "held_out": int(k in deferred),
                        "one_miss_excludes": "|".join(single_miss),
                        "in_smallest_joint_miss_sets": sum(k in s for s in common),
                        "size_needed": len(common[0]),
                        "smallest_joint_miss_sets": " or ".join(
                            describe(s) for s in common
                        ),
                    }
                )
    return margins, per_run, shortlist

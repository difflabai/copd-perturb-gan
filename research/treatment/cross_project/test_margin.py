"""Exhaust small shared-drug problems and independently replay published limits."""

import csv
import random
from itertools import combinations, product
from pathlib import Path

from margin import (
    LABELS,
    REPEATS,
    TESTS,
    UNRESTRICTED,
    family_floor,
    force,
    stops,
    upper,
)


def brute(a, n, target=2):
    result = []
    for passed in product((0, 1), repeat=len(a)):
        row = dict(zip(a, passed, strict=True))
        score = min(sum(row[k] * a[k][j] for k in a) for j in range(n))
        result.append((row, score))
    for size in range(len(a) + 1):
        minimal = [
            s
            for s in combinations(sorted(a), size)
            if not any(v >= target and not any(r[k] for k in s) for r, v in result)
        ]
        if minimal:
            break
    return max(s for _, s in result), minimal, result


def test_small():
    rng = random.Random(8197)
    for n in (1, 2):
        options = [x for x in product((-1, 0, 1), repeat=n) if any(x)]
        for _ in range(60):
            a = {i: rng.choice(options) for i in range(rng.randrange(7))}
            top, smallest, res = brute(a, n)
            assert top == upper(a, n)
            assert stops([(a, n)]) == smallest
            needed = force(a, n)
            assert (needed is None) == (top < 2)
            if needed is not None:
                bad = [r for r, s in res if s < 2]
                assert all(any(r[k] != v for k, v in needed) for r in bad)
                for length in range(len(needed)):
                    for subset in combinations(a, length):
                        assert (
                            len({tuple(r[k] for k in subset) for r in bad}) == 2**length
                        )
    assert upper({"same": (1, -1), "second": (0, 1), "first": (1, 0)}, 2) == 1
    assert (
        upper({"flip": (1, -1), "first": (1, 0), "second": (0, 1), "other": (0, 1)}, 2)
        == 1
    )
    assert family_floor(
        {"a": 1, "b": 1, "c": 1, "d": -1}, {"a": 1, "b": 1, "c": 2, "d": 3}
    ) == (2, 0.5)
    groups = [({k: (1,) for k in triple}, 1) for triple in ("abc", "abd")]
    assert stops(groups) == [("a", "b")]


def test_release():
    folder = Path(__file__).resolve().parents[3] / "docs" / "searches"

    def table(name):
        with (folder / (name + ".csv")).open(newline="") as stream:
            return list(csv.DictReader(stream))

    margins = table("margins")
    runs = table("run-limits")
    methods = table("comparisons-needed")
    first = table("fewest-tests")
    for scenario in (UNRESTRICTED, REPEATS):
        for disease in LABELS:
            active = {
                r["key"]: r
                for r in first
                if r["disease"] == disease
                and r["scenario"] == scenario
                and r["held_out"] == "0"
            }
            root = {
                r["key"]: r for r in table("remaining-drugs") if r["disease"] == disease
            }
            groups = []
            for name, tests in TESTS.items():
                (row,) = [
                    r
                    for r in margins
                    if r["disease"] == disease
                    and r["scenario"] == scenario
                    and r["comparison"] == name
                ]
                sides = {
                    k: dict(
                        item.split("=") for item in root[k]["affected_lists"].split("|")
                    )
                    for k in active
                }
                a = {
                    k: tuple(
                        {"first": 1, "second": -1, None: 0}[s.get(t)] for t in tests
                    )
                    for k, s in sides.items()
                    if set(tests) & s.keys()
                }
                groups.append((a, len(tests)))
                top, minimum, res = brute(a, len(tests))
                assert top == int(row["best_in_every_run"])
                assert len(minimum[0]) == int(row["fewest_misses_to_rule_out"])
                if top >= 2:
                    cols = {r["name"]: k for k, r in active.items()}
                    need = {
                        cols[w]: v
                        for v, suffix in enumerate(("misses", "passes"))
                        for w in row["example_required_" + suffix].split("|")
                        if w
                    }
                    assert len(need) == int(row["minimum_results_to_guarantee"])
                    assert min(s for r, s in res if need.items() <= r.items()) >= 2
                for j, t in enumerate(tests):
                    (run,) = [
                        r
                        for r in runs
                        if r["scenario"] == scenario
                        and r["disease"] == disease
                        and r["comparison"] == t
                    ]
                    (method,) = [
                        r
                        for r in methods
                        if r["disease"] == disease and r["comparison"] == t
                    ]
                    assert int(run["forward_max"]) == sum(v[j] == 1 for v in a.values())
                    if scenario == UNRESTRICTED:
                        assert run["forward_max"] == method["maximum"]
                        assert int(run["reverse_max"]) == -int(method["minimum"])
            assert stops(groups) == (
                [("CHEMBL107", "CHEMBL571546")] if disease == "Osteoporosis" else [()]
            )
    print("All shared outcomes, observed limits and joint stopping sets checked.")


if __name__ == "__main__":
    test_small()
    test_release()

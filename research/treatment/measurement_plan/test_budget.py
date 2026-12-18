"""Cross-check the exact budget, overlap and simultaneous model comparisons."""

import itertools
import unittest

import numpy as np
import pandas as pd

import budget as b
from common import HERE, load


def combinations(n):
    return np.array(list(itertools.product([False, True], repeat=n)))


def brute(active, t, w, preset):
    allowed = [
        x
        for x in combinations(active.shape[1])
        if x[preset].all() and (active[:, ~x].sum(axis=1) <= w).all()
    ]

    def order(x):
        return (
            x.sum(),
            -t.under_peak[x].sum(),
            t.warning[x].sum(),
            -t.n[x].ge(3).sum(),
            -active[:, x].sum(),
            tuple(np.flatnonzero(x)),
        )

    return min(allowed, key=order)


class BudgetTests(unittest.TestCase):
    def test_small_budgets_exhaustive(self):
        rng = np.random.default_rng(6027)
        for n in range(3, 9):
            meta = pd.DataFrame(
                {
                    "under_peak": rng.random(n) < 0.3,
                    "warning": rng.random(n) > 0.6,
                    "n": rng.integers(1, 6, n),
                }
            )
            meta.warning &= ~meta.under_peak
            m = rng.integers(0, 2, size=(5, n))
            for preset in [np.zeros(n, dtype=bool), rng.random(n) < 0.2]:
                for w in [0, 1, 2, n]:
                    best = b.choose(m, meta, w, preset)
                    np.testing.assert_array_equal(best, brute(m, meta, w, preset))
                    self.assertEqual(best.sum(), b.audit_size(m, w, preset))

    def test_counterexample_to_choosing_by_influence(self):
        # The first column is a tempting pick. The remaining constraints need
        # the second and third columns even if the first one has been read.
        m = np.array(
            [
                [1, 1, 0, 0, 0],
                [1, 0, 1, 0, 0],
                [0, 1, 0, 1, 0],
                [0, 0, 1, 0, 1],
                [1, 1, 0, 0, 0],
                [1, 0, 1, 0, 0],
            ]
        )
        flags = pd.DataFrame({"n": [3] * 5, "under_peak": False, "warning": False})
        preset = np.zeros(5, dtype=bool)
        np.testing.assert_array_equal(b.choose(m, flags, 1, preset), [0, 1, 1, 0, 0])
        self.assertEqual(b.ambiguity(m, b.greedy(m, flags, preset, 2)).max(), 2)

    def test_shared_answer_prevents_incompatible_wins(self):
        m = np.array([[1, -1], [-1, 1]])
        self.assertEqual(np.maximum(m, 0).sum(axis=1).min(), 1)
        self.assertEqual(b.max_common(m), 0)
        self.assertEqual(b.enumerate_margin(m), 0)

    def test_whole_margin_by_exhaustion(self):
        random = np.random.default_rng(18)
        for size in range(10):
            for steps in [1, 4, 7]:
                m = random.integers(-1, 2, size=(steps, size))
                answer = (m @ combinations(size).T).min(axis=0).max()
                self.assertEqual(answer, b.max_common(m))
                self.assertEqual(answer, b.enumerate_margin(m))

    def test_bounds_are_sharp_for_any_fixed_answers(self):
        m = np.array([[1, 1, 0, -1, 0, -1], [1, -1, 1, 0, -1, 0]])
        for known in combinations(6):
            for result in combinations(int(known.sum())):
                possible = (m[:, known] @ result)[:, None] + m[
                    :, ~known
                ] @ combinations(int((~known).sum())).T
                np.testing.assert_array_equal(
                    np.ptp(possible, axis=1), b.ambiguity(m, known)
                )

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            b.choices(pd.DataFrame({"a": [1] * 10}), ["a"])
        with self.assertRaises(ValueError):
            b.max_common(np.array([[0, 2]]))
        with self.assertRaises(ValueError):
            b.choose(
                np.array([[1, 2]]), pd.DataFrame({"n": [1, 2]}), 1, np.zeros(2, bool)
            )

    def test_sheet_union_and_exact_conditions(self):
        f = HERE / "budget"
        q = load(f / "questions.csv")
        e = load(f / "effects.csv")
        z = load(f / "bounds.csv")
        h = load(f / "picks.csv")
        p = load(f / "plans.csv")
        self.assertEqual(q.combined.sum(), 68)
        self.assertEqual(q[q.combined].key.nunique(), 66)
        self.assertEqual(q.groupby("disease").key.nunique().sum(), len(q))
        self.assertEqual(q.all_three.sum(), 18)
        t = e.merge(q[[*b.KEY, "direct_open"]], on=b.KEY, validate="m:1")
        self.assertTrue(t.open.equals(t.direct_open))
        self.assertEqual(len(t), len(e))
        self.assertEqual(len(z), 84)
        sets = {
            k: set(map(tuple, a[b.KEY].to_numpy()))
            for k, a in h.groupby(["disease", "version", "method"])
        }
        for row in z.itertuples():
            ids = (row.disease, row.version)
            first = sets[(*ids, row.method)]
            second = sets[(*ids, row.reference)]
            self.assertEqual(len(first), 10)
            self.assertEqual(len(second), 10)
            self.assertEqual(row.shared, len(first & second))
            a = e[
                (e.disease == row.disease)
                & (e.version == row.version)
                & (e.method == row.method)
                & (e.reference == row.reference)
            ]
            for direction, expected in [(1, first - second), (-1, second - first)]:
                self.assertEqual(
                    set(map(tuple, a.loc[a.direction == direction, b.KEY].to_numpy())),
                    expected,
                )
            self.assertEqual(row.width, int(a.open.sum()))
            self.assertEqual(row.minimum, -sum(a.open & a.direction.eq(-1)))
            self.assertEqual(row.maximum, sum(a.open & a.direction.eq(1)))
        selected = p[
            (p.objectives == "combined")
            & (p.include_first == "19 shared")
            & (p.limit == 1)
            & p.selected
        ]
        self.assertEqual((len(selected), int(selected.included.sum())), (55, 19))
        partial = e[e.open].merge(
            selected[b.KEY], on=b.KEY, validate="m:1", how="left", indicator=True
        )
        left = partial[partial._merge.eq("left_only")]
        self.assertEqual(len(left), 35)
        self.assertTrue(
            left.groupby(["disease", "version", "method", "reference"])
            .size()
            .eq(1)
            .all()
        )


if __name__ == "__main__":
    unittest.main()

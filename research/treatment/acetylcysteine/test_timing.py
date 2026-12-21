"""Tiny margins checked by exhaustive enumeration, plus published aggregate checks."""

import unittest
from itertools import combinations_with_replacement, permutations, product

import numpy as np
import pandas as pd
from timing import HERE, burden, first_limits, independent, overlap


def histogram(days):
    return np.bincount(days, minlength=3)


class Limits(unittest.TestCase):
    def test_first_limits_all_small_margins(self):
        tested = 0
        for n in range(1, 5):
            choices = list(combinations_with_replacement(range(3), n))
            for m in range(n + 1):
                for start, event, end in product(
                    choices,
                    combinations_with_replacement(range(3), m),
                    combinations_with_replacement(range(3), n - m),
                ):
                    margins = tuple(map(histogram, [start, event, end]))
                    # Every possible explanation of the margins, independently
                    # of the cumulative count and transport algorithms.
                    upper = event + end
                    scores = [
                        sum(t == s for t, s in zip(order[:m], event, strict=True))
                        for order in set(permutations(start))
                        if all(t <= s for t, s in zip(order, upper, strict=True))
                    ]
                    if not scores:
                        with self.assertRaises(ValueError):
                            first_limits(*margins)
                    else:
                        self.assertEqual(
                            first_limits(*margins), (min(scores), max(scores))
                        )
                    tested += 1
        self.assertGreater(tested, 2000)

    def test_integer_transport(self):
        cases = [
            ([1], [1], [0]),
            ([2, 1], [1, 1], [0, 1]),
            ([1, 0, 2], [0, 1, 1], [0, 0, 1]),
            ([3, 2, 2], [2, 1, 1], [0, 1, 2]),
            ([2, 0, 1], [0, 0, 0], [1, 0, 2]),
        ]
        for x in cases:
            self.assertEqual(independent(*x), first_limits(*x))

    def test_no_matching_needed(self):
        with self.assertRaises(ValueError):
            first_limits([1, 0], [1, 0], [0, -1])
        with self.assertRaises(ValueError):
            first_limits([0, 2], [1, 0], [0, 1])
        with self.assertRaises(ValueError):
            first_limits([1.0], [1], [0])
        with self.assertRaises(ValueError):
            overlap([1], [1], -1)
        with self.assertRaises(ValueError):
            burden(2, 1, 2, 1, 0, 0)
        self.assertEqual(burden(2, 1, 2, 1, 0, 1), (0, 0))

    def test_outer_matching(self):
        for n in range(1, 5):
            for m in range(n + 1):
                for start, event in product(
                    combinations_with_replacement(range(3), n),
                    combinations_with_replacement(range(3), m),
                ):
                    a, b = map(histogram, [start, event])
                    before = (a.copy(), b.copy())
                    for j in (0, 1, 2):
                        maximum = max(
                            sum(
                                abs(s - e) <= j
                                for s, e in zip(order, event, strict=True)
                            )
                            for order in permutations(start, m)
                        )
                        self.assertEqual(overlap(a, b, j), maximum)
                    np.testing.assert_array_equal((a, b), before)

    def test_direction_and_denominators(self):
        x = pd.read_csv(HERE / "episode_ranges.csv")
        self.assertEqual(len(x), 35)
        a = x[x.endpoint.eq("treated")].set_index(
            ["source", "restriction"], verify_integrity=True
        )
        for row in x.itertuples():
            self.assertAlmostEqual(
                row.low_per100, 100 * (row.NAC_min / 464 - row.placebo_max / 460)
            )
            self.assertAlmostEqual(
                row.high_per100, 100 * (row.NAC_max / 464 - row.placebo_min / 460)
            )
        self.assertTrue(a.loc["reported", "high_per100"].lt(0).all())
        alt = a.loc["medication subtotal"]
        self.assertGreater(alt.loc["counts only", "high_per100"], 0)
        self.assertLess(alt.loc["within 2 days", "high_per100"], 0)
        self.assertGreater(alt.loc["within 7 days", "high_per100"], 0)
        q = pd.read_csv(HERE / "tipping.csv").set_index("source")
        self.assertTrue(pd.isna(q.loc["reported", "minimum_window"]))
        self.assertEqual(q.loc["medication subtotal", "minimum_window"], 5)
        self.assertEqual(q.loc["medication subtotal", "needed"], 38)


if __name__ == "__main__":
    unittest.main()

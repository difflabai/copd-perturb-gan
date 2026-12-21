"""Unreported COPD terms remain unknown in all observed comparisons."""

import unittest
from fractions import Fraction

import pandas as pd

from iteration_scope import local_imports

with local_imports():
    import air_reports as air
    from air_reports import Trial


class Reports(unittest.TestCase):
    def setUp(self):
        cols = [
            "term",
            "trial",
            "a",
            "n",
            "b",
            "m",
            "has_copd_term",
            "status",
            "against",
        ]
        self.q = pd.DataFrame(
            [
                (air.MAIN, "A", 1, 100, 4, 100, True, "complete", "placebo"),
                (air.MAIN, "B", "", "", "", "", False, "absent", "placebo"),
                (air.data.TOTAL, "A", 20, 100, 20, 100, True, "complete", "placebo"),
                (air.data.TOTAL, "B", 3, 20, 4, 30, False, "complete", "placebo"),
            ],
            columns=cols,
        )

    def test_unbalanced(self):
        x = [Trial(10, 100, 5, 50), Trial(1, 10, 10, 100)]
        self.assertEqual(
            air.weighted(x), (0, Fraction(100 * 50, 150) + Fraction(1000, 110))
        )

    def test_sign(self):
        x = air.describe(self.q[self.q.term.eq(air.MAIN)])
        self.assertEqual(
            (x["n"], x["m"], x["complete"], x["per_1000"]), (100, 100, 1, -30)
        )

    def test_no_fill(self):
        orig = self.q.copy()
        scenarios, missing = air.scenarios(self.q)
        pd.testing.assert_frame_equal(self.q, orig)
        self.assertEqual(missing.trial.tolist(), ["B"])
        self.assertEqual(len(scenarios), 3)
        self.assertEqual(scenarios[0]["least_exclusive_treated_to_erase_direction"], 3)
        self.assertGreater(scenarios[1]["estimate"], scenarios[0]["estimate"])

    def test_arm_limit(self):
        self.q.loc[self.q.term.eq(air.data.TOTAL), "a"] = 1
        with self.assertRaises(ValueError):
            air.scenarios(self.q)

    def test_ceil(self):
        rows = [Trial(1, 100, 4, 100)]
        possible = [Trial(5, 90, 10, 10), Trial(1, 50, 3, 150)]
        self.assertIsNone(air.minimum(rows, possible))
        possible.append(Trial(4, 100, 2, 100))
        self.assertEqual(air.minimum(rows, possible), 3)
        self.assertEqual(air.minimum(rows, [Trial(3, 100, 2, 100)]), 3)

    def test_no_known_counts(self):
        self.q.loc[self.q.status.eq("absent"), "status"] = "incomplete"
        with self.assertRaises(ValueError):
            air.scenarios(self.q)

    def test_empty(self):
        x, y = air.scenarios(self.q[self.q.has_copd_term])
        self.assertEqual(len(x) + len(y), 0)


if __name__ == "__main__":
    unittest.main()

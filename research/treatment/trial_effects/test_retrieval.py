import itertools
import unittest

import numpy as np
import pandas as pd

from retrieve import LABELS, allocate, average, complete, evaluate, leave_out, limits


class Scoring(unittest.TestCase):
    def test_ties(self):
        choose, w = allocate([5, 5, 5, 2], ["C", "B", "A", "D"], 2)
        np.testing.assert_equal(choose, [0, 1, 1, 0])
        np.testing.assert_allclose(w, [2 / 3, 2 / 3, 2 / 3, 0])
        hard, soft = allocate([1, 2, 3], ["A", "B", "C"], 2)
        np.testing.assert_equal(hard, soft)
        for args in (([1, 2], ["x", "x"], 1), ([np.nan], ["x"], 1), ([1], ["x"], 2)):
            with self.assertRaises(ValueError):
                allocate(*args)

    def test_unknown(self):
        y = np.array([1, 0, np.nan, np.nan, np.nan])
        for a, b in [
            ([1, 0, 1, 0, 1], [0, 1, 0, 1, 1]),
            ([1, 0, 0.5, 0.5, 0], [0, 0.5, 1, 0.5, 0]),
        ]:
            brute = [
                np.array([1, 0, *values]) @ (np.array(a) - np.array(b))
                for values in itertools.product((0, 1), repeat=3)
            ]
            np.testing.assert_allclose(limits(y, a, b), (min(brute), max(brute)))
        self.assertEqual(limits(y, [0, 0, 1, 1, 1], [0, 0, 1, 1, 1]), (0.0, 0.0))

    def test_tied_ap(self):
        y = np.array([1, 0, 1, 0, np.nan])
        self.assertAlmostEqual(average(y, [1, 1, 1, 1, 2]), 0.5)
        self.assertAlmostEqual(average(y, [4, 3, 3, 1, 5]), 0.5 + 1 / 3)
        self.assertTrue(np.isnan(average(np.zeros(4), np.arange(4))))

    def data(self):
        t = pd.DataFrame({"name": list("ABCDEFGHIJKL")})
        t["parent"] = t.name
        t["trial"] = "N" + t.name
        t["outcome"] = ["pass"] * 6 + ["fail"] * 6
        t["covered"] = [True] * 11 + [False]
        t["genes"] = ["P|Q", "R|Q"] + list("ACEFGHIJKL")
        for rule in LABELS:
            t[rule] = np.arange(12)
        t["separate"] = -t.direct
        return t

    def test_requirements(self):
        t = self.data()
        rows = list(leave_out(t))
        self.assertEqual(
            [(k, len(v)) for k, v in rows],
            [("all", 12), ("covered", 11), ("omit_Q", 10)],
        )
        g = complete([evaluate(x, 0, 5, k)[-1] for k, x in rows])
        self.assertTrue(g[0]["eligible_for_followup"])
        t["direct"] = t.separate
        g = complete([evaluate(t, 0, 5, "all")[-1]])
        self.assertFalse(g[0]["eligible_for_followup"])
        t["outcome"] = "pass"
        self.assertFalse(evaluate(t, 0, 5, "all")[-1]["enough"])

    def test_small_omission(self):
        t = self.data()
        g = complete(
            [evaluate(t, 0, 5, "all")[-1], evaluate(t.head(4), 0, 5, "omit_Q")[-1]]
        )
        self.assertFalse(g[0]["all_shared_omissions"])
        self.assertFalse(g[0]["eligible_for_followup"])

    def test_off_panel(self):
        t = self.data()
        t.loc[0, "outcome"] = "missing"
        with self.assertRaises(ValueError):
            evaluate(t, 0, 5, "all")

"""Dose overlap and disjoint-exposure controls."""

import unittest

import numpy as np
import pandas as pd

from curves import adjacency, collapse, flanks, grouped


class Curves(unittest.TestCase):
    def test_no_chaining(self):
        a = [1, 1.001, 1.009, 1.018]
        np.testing.assert_array_equal(grouped(a), [1, 1, 1, 1.018])

    def test_missing_flank(self):
        a = pd.DataFrame(
            {
                "anchor": [0.039, 0.156, 0.625],
                "A549": [0.90, 0.82, 0.90],
                "panel": [1, 0.88, 0.71],
                "lines": [111, 302, 299],
            }
        )
        for amt, k in [
            (0.001, "unknown"),
            (0.123, "pass"),
            (0.37, "fail"),
            (0.156, "pass"),
        ]:
            self.assertEqual(flanks(a, amt)["growth_check"], k)
        a.loc[0, "lines"] = 90
        self.assertEqual(flanks(a, 0.041)["growth_check"], "unknown")
        a.loc[0, "A549"] = 0.80
        self.assertEqual(flanks(a, 0.041)["growth_check"], "fail")
        self.assertEqual(flanks(a, 0.156)["growth_check"], "pass")

    def test_competing_run(self):
        def series(weak):
            t = pd.DataFrame(
                {
                    "key": "id",
                    "name": "test",
                    "pert_dose": [0.041, 0.123, 0.1235, 0.37, 0.999996],
                    "sig_id": list("abcde"),
                    "growth_check": "pass",
                    "weakest": [1, 1, weak, 1, 1],
                    "under_il13": 1,
                }
            )
            return collapse(t)

        t = series(-0.2)
        self.assertEqual(t.status.tolist(), ["pass", "fail", "pass", "outside"])
        self.assertEqual(adjacency("id", t)["confirmed"], 0)
        self.assertEqual(adjacency("id", series(0.2))["confirmed"], 2)
        self.assertEqual(adjacency("id", series(0.2).iloc[:1])["decision"], "unknown")
        t.loc[1, "status"] = "unknown"
        self.assertEqual(adjacency("id", t)["decision"], "unknown")

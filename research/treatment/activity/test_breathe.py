import unittest

import pandas as pd

from breathe import comparisons, rules
from trials import HERE


class TestConcurrent(unittest.TestCase):
    def test_intersection(self):
        t = pd.DataFrame(
            {
                "extra": [1, 1, 0, 0],
                "walk": [305] * 4,
                "walk_post": [335, 334, 335, 335],
                "cat": [4, 4, 4, 4],
                "cat_post": [2, 2, 2, 2],
                "d12": [9, 9, 9, 9],
                "d12_post": [6, 6, 7, 3],
                "mmrc": [1, 1, 0, 1],
                "mmrc_post": [1, 0, 0, 0],
                "ratio": [61, 71, 59, 66],
            }
        )
        q = {k: (v.tolist(), possible.tolist()) for k, v, possible in rules(t)}
        self.assertEqual(q["walk30+cat2+d12_3"][0], [True, False, False, True])
        self.assertEqual(q["walk30+cat2+d12_3+mmrc"][0], [False, False, False, True])
        self.assertEqual(q["walk30+cat2+d12_6"][0], [False, False, False, True])
        self.assertFalse(any(q["walk30+cat3"][0]))
        self.assertEqual(q["mmrc"][1], [True, True, False, True])
        self.assertEqual(len(comparisons(t)), 56)

    def test_bounds(self):
        df = pd.read_csv(HERE / "concurrent.csv")
        self.assertEqual(len(df), 56)
        for _, t in df[df["sample"] == "complete"].groupby("endpoint"):
            a = t.set_index("missing")
            self.assertEqual(
                a.loc["worst", "extra_success"], a.loc["available", "extra_success"]
            )
            self.assertEqual(
                a.loc["worst", "control_success"],
                a.loc["available", "control_success"] + 3,
            )
            self.assertEqual(
                a.loc["best", "extra_success"], a.loc["available", "extra_success"] + 4
            )
        cut = df[df["sample"] == "ratio_below_70"]
        self.assertTrue((cut["missing"] == "available").all())
        self.assertTrue((cut["extra_n"] + cut["control_n"] == 40).all())

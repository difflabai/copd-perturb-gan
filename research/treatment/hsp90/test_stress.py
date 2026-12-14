"""Test controls that could change a follow-up decision."""

import unittest

import numpy as np
import pandas as pd

# isort: off
from stress import leave_one, unit
from windows import decide
from harmine import colcheck, IDS
# isort: on


class Robustness(unittest.TestCase):
    def test_leave_gene(self):
        rng = np.random.default_rng(733)
        a = rng.normal(size=17) + 0.3
        b = rng.normal(size=(8, 17)) + 0.7
        t = leave_one(a, b)
        for j in range(17):
            use = np.arange(17) != j
            np.testing.assert_allclose(
                t[:, j], unit(b[:, use]) @ unit(a[use]), atol=1e-13
            )

    def test_require_every_run(self):
        a = pd.DataFrame(
            {
                "window": ["low", "low", "high"],
                "minimum": [1, 1, 1],
                "all": [1, 1, 1],
                "drop ten": [1, 1, 1],
                "drop ten_n": [7, 8, 8],
            }
        )
        self.assertEqual(decide(a, "pass")["strict"], "pass")
        self.assertEqual(decide(a.iloc[:2], "pass")["strict"], "unknown")
        self.assertEqual(decide(a, "unknown")["strict"], "unknown")
        self.assertEqual(decide(a, "fail")["strict"], "fail")
        a.loc[0, "drop ten_n"] = 6
        self.assertEqual(decide(a, "pass"), {"original": "pass", "strict": "fail"})
        a.loc[1, "minimum"] = 0
        self.assertEqual(decide(a, "unknown")["original"], "fail")
        self.assertEqual(decide(a.iloc[:0], "unknown")["strict"], "unknown")

    def test_sign_and_percentile(self):
        axis = pd.Series([2.0, 1.0, 4.0, 8.0])
        data = pd.DataFrame([-axis, axis], index=["CHEMBL269538", "control"])
        people = pd.DataFrame([axis] * 8)
        external = pd.DataFrame({x: axis for x in IDS})
        r = colcheck("10", data, axis, axis, people, {"smoke": -axis}, external, 0.06)
        self.assertAlmostEqual(r.iloc[0]["opposition"], 1)
        self.assertAlmostEqual(r.iloc[0]["weakest"], 1)
        self.assertEqual(r.iloc[0]["positive_people"], 8)
        self.assertEqual(r.iloc[0]["percentile"], 100)
        self.assertAlmostEqual(r.iloc[1]["external"], -1)

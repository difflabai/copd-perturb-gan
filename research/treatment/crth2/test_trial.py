"""Aggregate trial consistency and uncertainty checks."""

import os
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from registry_trial import HERE, bounds, compare, ordered, read, risk, wilson


class Check(unittest.TestCase):
    def test_trial_groups(self):
        q = ordered(
            [{"groupId": 9, "value": 3}, {"groupId": 7, "value": 5}],
            {"AZD1981": 7, "Placebo": 9},
            "value",
        )
        np.testing.assert_array_equal(q, [5.0, 3.0])

    def test_risk(self):
        n = np.array([5, 8])
        k = np.array([2, 0])
        a = risk(k, n)
        b = risk(k[::-1], n[::-1])
        self.assertAlmostEqual(a["lo"], -b["hi"])
        self.assertAlmostEqual(a["hi"], -b["lo"])
        self.assertAlmostEqual(a["diff"], 0.4)
        self.assertAlmostEqual(wilson(0, 8)[0], 0.0)
        with self.assertRaises(ValueError):
            wilson(5, 4)

    def test_missing(self):
        x = np.array([1.0, 2.0])
        n = np.array([2, 2])
        self.assertEqual(bounds(x, n, n, 0, 3), (-1.0, -1.0))
        low, high = bounds(x, n, n + 1, 0, 3)
        self.assertAlmostEqual(low, -5 / 3)
        self.assertAlmostEqual(high, 1 / 3)
        with self.assertRaises(ValueError):
            bounds(x, n, n - 1, 0, 3)

    def test_summary(self):
        x = pd.read_csv(HERE / "contrasts.csv").set_index("endpoint")
        self.assertTrue(pd.isna(x.loc["walk_m", "raw"]))
        self.assertGreater(x.loc["Clinical COPD Questionnaire", "scale_lo"], -0.4)
        self.assertAlmostEqual(x.loc["FEV1", "raw"], -0.004)
        self.assertAlmostEqual(x.loc["FEV1", "published"], -0.015)

    @unittest.skipUnless("AZ" in os.environ, "optional public registry record")
    def test_source(self):
        t, v = compare(read(Path(os.environ["AZ"])))
        self.assertEqual(len(t), 7)
        self.assertEqual(v.active_n.tolist(), [61] * 4)
        self.assertEqual(v.placebo_n.tolist(), [57, 57, 56, 56])
        row = t.loc[t.endpoint.eq("Clinical COPD Questionnaire")].iloc[0]
        self.assertEqual(row.active_n + row.placebo_n, 114)


if __name__ == "__main__":
    unittest.main()

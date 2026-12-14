"""Small tests for the pairing, uncertainty and concentration calculations."""

import unittest

import numpy as np
import pandas as pd

from contrasts import contrast, decide, favorable_limits, pair_range
from shape import curve, evaluate, limits


class Functional(unittest.TestCase):
    def test_signs(self):
        x = np.array([1.0, 4.0, 7.0])
        y = x + 2
        lo, hi, *_ = pair_range(y, x)
        self.assertEqual((lo, hi), (1, 3))
        lo, hi, *_ = pair_range(y + 5, x)
        self.assertEqual((lo, hi), (3, 3))

    def test_extremes(self):
        z = favorable_limits(np.array([1, 3, 5, 6]), 0.25, True)
        np.testing.assert_allclose(z[1], [0.75, 0.75, 0.75, 5.75])
        np.testing.assert_allclose(z[2], [1.25, 6.25, 6.25, 6.25])

    def test_replicates(self):
        ref = favorable_limits(np.array([-3.0, -2.0]), 0.1, False)
        active = favorable_limits(np.array([-0.4, -1.0]), 0.1, False)
        r = contrast(ref, active, -1, 1)
        self.assertEqual(r["donors"], 1)
        self.assertEqual(r["min_improved"], 1)
        self.assertAlmostEqual(r["favorable"], 1.8)
        self.assertAlmostEqual(r["lower"], 1.6)
        self.assertAlmostEqual(r["treated_minus_vehicle"], -1.8)

    def test_rule(self):
        table = pd.DataFrame(
            {
                "figure": ["2A", "2B", "6B"],
                "condition": ["50", "50", "20"],
                "acy_um": [10] * 3,
                "donors": [4, 4, 3],
                "min_improved_stress": [1, 3, 2],
                "lower": [1, 2, 3],
            }
        )
        self.assertTrue(decide(table).seek_replication.item())
        table.loc[2, "min_improved_stress"] = 1
        self.assertFalse(decide(table).seek_replication.item())
        table.loc[2, "min_improved_stress"] = 3
        table.loc[1, "lower"] = 0
        self.assertFalse(decide(table).seek_replication.item())

    def test_shape(self):
        data = {0: np.zeros(3), 1: np.array([2.0, 2.0, 3.0]), 10: np.full(3, 10.0)}
        points = list(data.values())
        raw = limits(points, 0, True)
        np.testing.assert_allclose(raw, [0.2, 0.25, 0.2, 0.25])
        high = limits(points, 0.1, True)
        self.assertLess(high[2], 0.2)
        self.assertGreater(high[3], 0.25)
        self.assertTrue(evaluate(data, 0.1, 0.5).omit_below_half.item())
        for h in [0.01, 0.5, 1.0, 2.0, 10.0]:
            self.assertGreater(curve(1.0, 0.5, h) / curve(10.0, 0.5, h), 0.5)


if __name__ == "__main__":
    unittest.main()

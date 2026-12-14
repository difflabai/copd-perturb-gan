"""Check product limits, hashing, axes and exposed inputs without trial outcomes."""

import unittest

import numpy as np
import pandas as pd

from forecast import arm_metrics, decode
from survival import km, lookup, metrics, split, training


class KaplanMeier(unittest.TestCase):
    def test_ties(self):
        curve = km([4, 4, 5, 710], [1, 0, 1, 0])
        np.testing.assert_allclose(
            lookup(curve, [0, 4, 5, 710, 711]), [1, 0.75, 0.375, 0.375, 0.375]
        )
        self.assertEqual(lookup(curve, 4, True), 1)
        self.assertEqual(lookup(curve, 5, True), 0.75)
        self.assertAlmostEqual(metrics(curve)["days365"], 4 + 0.75 + 360 * 0.375)

    def test_day_zero(self):
        curve = km([0, 0, 500, 700], [1, 0, 0, 1])
        self.assertEqual(metrics(curve)["risk365"], 0.25)
        self.assertEqual(metrics(curve)["risk700"], 1)
        self.assertAlmostEqual(metrics(curve)["days700"], 525)

    def test_weighted(self):
        a = km([1, 3, 5], [1, 1, 0], [2, 0, 1])
        expected = km([1, 1, 5], [1, 1, 0])
        np.testing.assert_allclose(
            lookup(a, np.arange(8)), lookup(expected, np.arange(8))
        )
        with self.assertRaises(ValueError):
            km([1, 2], [1, 2])
        with self.assertRaises(ValueError):
            km([1, 2], [1, 0], [1, -1])

    def test_extrapolation(self):
        metrics0 = metrics(km([1, 10], [1, 0]))
        self.assertEqual(metrics0["risk700"], 0.5)
        self.assertEqual(metrics0["days700"], 350.5)

    def test_partition(self):
        frame = pd.DataFrame(
            {
                "row": np.arange(3, 927),
                "arm": [0] * 460 + [1] * 464,
                "day": 72,
                "event": 0,
            }
        )
        ix = split(frame)
        self.assertEqual(sorted(np.bincount(ix)), [307, 308, 309])
        full = training(frame, 1, "full")
        half = training(frame, 1, "half")
        self.assertTrue(set(half.row) <= set(full.row))
        table = frame.sample(frac=1, random_state=108)
        table = table.assign(fold=split(table)).sort_values("row")
        np.testing.assert_array_equal(table.fold, ix)
        frame.loc[ix == 1, "day"] = 22
        frame.loc[ix == 1, "event"] = 1
        pd.testing.assert_frame_equal(half, training(frame, 1, "half"))
        pd.testing.assert_frame_equal(full, training(frame, 1, "full"))
        self.assertEqual(arm_metrics(full, 0)["exponential"]["days700"], 700.0)

    def test_decode(self):
        x = np.zeros((4096, 3))
        x[:, 1] = np.r_[np.repeat(-0.5, 2048), np.repeat(717.2, 2048)]
        x[:2048, 2] = 0.5
        metrics0, raw = decode(x, np.zeros(3), np.ones(3))
        self.assertEqual(raw.min(), -0.5)
        for arm in (0, 1):
            self.assertAlmostEqual(metrics0[arm]["risk365"], 0.5)
            self.assertAlmostEqual(metrics0[arm]["days700"], 350)


if __name__ == "__main__":
    unittest.main()

"""Synthetic checks for paired forecasts and decision transfer."""

from dataclasses import replace
from unittest import TestCase

import numpy as np
import pandas as pd

from score_context import MAIN, MEAN, RULES, boot, score, sign_score
from preferences import ALL, Pool
from xfer_assay import five


class TestPair(TestCase):
    def test_resamples(self):
        w = boot(["A", "B", "A", "C"])
        np.testing.assert_array_equal(w[:, 0], w[:, 2])
        np.testing.assert_allclose(w.sum(1), 1.0)
        self.assertTrue((w[:, 0] == 0).any())

    def test_zero(self):
        z = np.eye(3)
        m = np.zeros_like(z)
        v = np.array([1.0, -2.0, 0.0])
        self.assertAlmostEqual(sign_score(m, z, v), 0.5)
        self.assertAlmostEqual(sign_score(z, z, v), 1.0)
        self.assertIsNone(sign_score(z, m, v))

    def test_difference(self):
        z = np.eye(4)
        predictions = {k: np.zeros_like(z) for k in RULES}
        predictions[MAIN] = z
        stats = score(predictions, z, list("AABC"), z[:2], 1.0).set_index("method")
        self.assertEqual(stats.loc[MAIN, "mse"], 0.0)
        self.assertEqual(stats.loc[MEAN, "gain_low"], 0.25)
        self.assertEqual(stats.loc[MEAN, "sign_first"], 0.5)
        del predictions[MAIN]
        with self.assertRaises(ValueError):
            score(predictions, z, list("AABC"), z[:2], 1.0)


class TestPolicy(TestCase):
    def setUp(self):
        self.a = pd.DataFrame(
            {
                "key": list("abcdefghijkl"),
                "inchi": list("AABBCCDDEEFF"),
                "id": list("abcdefghijkl"),
            }
        )
        adj = np.eye(12)
        adj[0, 2] = adj[2, 0] = 1.0
        self.p = Pool(
            self.a.key.to_numpy(),
            np.ones((12, len(ALL) - 1)),
            adj,
            np.ones(12),
            None,
            0.05,
        )

    def test_one_anchor(self):
        self.assertEqual(five(self.a, self.p, np.ones(12)), list("acegi"))
        self.assertEqual(five(self.a, self.p, np.arange(12.0)), list("ljhfd"))
        self.assertEqual(five(self.a, self.p, np.ones(12), -1), list("adegi"))

    def test_no_labels(self):
        with self.assertRaises(ValueError):
            five(self.a, replace(self.p, y=np.ones(12)), np.ones(12))
        with self.assertRaises(ValueError):
            five(self.a.iloc[::-1], self.p, np.ones(12))
        with self.assertRaises(ValueError):
            five(self.a, self.p, np.full(12, np.nan))

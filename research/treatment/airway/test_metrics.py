"""Independent enumeration checks use artificial binary outcomes."""

import unittest
from itertools import combinations

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from metrics import correlation, holm_pair, intervals, swaps, uniforms


def picks(names, hits):
    return pd.DataFrame(
        {"name": list(names), "hit": hits, "rank": np.arange(1, len(names) + 1)}
    )


class Checks(unittest.TestCase):
    def test_exact(self):
        a = picks("ABCDE", [1] * 5)
        b = picks("FGHIJ", [0] * 5)
        different = swaps(a, b)
        self.assertEqual(different["assignments"], 252)
        self.assertAlmostEqual(different["p"], 1 / 252)
        self.assertAlmostEqual(different["p_rank"], 1 / 32)
        self.assertAlmostEqual(swaps(a, b.assign(name=a.name))["p"], 1 / 32)
        self.assertAlmostEqual(swaps(a, a)["p"], 1.0)
        self.assertTrue(np.isnan(intervals(a, b)["low"]))

    def test_uniform(self):
        for k in (1, 3, 5):
            for low in range(k + 1):
                x = [0, 1, 0, 0, 1, 1, 1]
                y = [0, 1, 0, 1, 1, 0, 1]
                pool = set(range(len(x)))
                counts = [
                    sum(x[i] for i in a) + sum(y[i] for i in b)
                    for a in combinations(pool, low)
                    for b in combinations(pool - set(a), k - low)
                ]
                mass = np.bincount(counts, minlength=k + 1) / len(counts)
                np.testing.assert_allclose(uniforms(x, y, low, k), mass)

    def test_multiplicity(self):
        np.testing.assert_allclose(holm_pair([0.041, 0.039]), [0.078, 0.078])
        np.testing.assert_allclose(holm_pair([0.01, 0.045]), [0.02, 0.045])

    def test_ties(self):
        x, y = np.array([1, 2, 3, 3, 5]), np.array([0.6, 0.6, 0.5, 0.9, 0.8])
        idx = np.random.default_rng(451).integers(0, len(x), size=(40, len(x)))
        self.assertAlmostEqual(
            correlation(x, y, idx)["spearman"], spearmanr(x, y).statistic
        )


if __name__ == "__main__":
    unittest.main()

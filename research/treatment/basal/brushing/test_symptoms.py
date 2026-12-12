import itertools
import unittest

import numpy as np

from symptoms import allocations, count, learning, measure


class ClinicalTests(unittest.TestCase):
    def test_participant_split(self):
        a = np.array([1.0, -2.0, 4.0, 0.0])
        b = np.arange(9.0) ** 2
        err = []
        for i, j in itertools.product(range(len(a)), range(len(b))):
            train_a, train_b = np.delete(a, i), np.delete(b, j)
            observed = [a[i], b[j]]
            both = np.r_[train_a, train_b].mean()
            err.append(
                [
                    np.mean(np.subtract(observed, fitted) ** 2)
                    for fitted in ([train_a.mean(), train_b.mean()], both, 0)
                ]
            )
        np.testing.assert_allclose(learning(a, b), np.mean(err, axis=0))

    def test_partitions_and_symmetry(self):
        w, c, q = allocations(13, 4)
        self.assertEqual(len(np.unique(w, axis=0)), 715)
        np.testing.assert_array_equal(
            np.sort(np.c_[c, q], axis=1), np.tile(np.arange(13), (715, 1))
        )
        np.testing.assert_allclose(w.sum(axis=1), 0, atol=1e-13)
        y = np.r_[np.ones(4), np.zeros(9)]
        m = measure(y, 4)
        reversed_arms = measure(y[::-1], 9)
        self.assertAlmostEqual(m["mean_advantage"], -1.0)
        self.assertAlmostEqual(m["mean_p"], 1 / 715)
        self.assertAlmostEqual(m["mean_p"], reversed_arms["mean_p"])
        self.assertAlmostEqual(m["error_reduction"], reversed_arms["error_reduction"])
        self.assertAlmostEqual(m["group_mse"], 0.0)

    def test_missing_controls(self):
        r = count(7, 1)
        self.assertLess(r["p_missing_other"], r["any_p"])
        self.assertGreater(r["p_missing_increase"], r["any_p"])

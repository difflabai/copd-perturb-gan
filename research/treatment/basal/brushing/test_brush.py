import unittest
from types import SimpleNamespace

import numpy as np

from brush import endpoints, estimate, holm, relabelings, value
from robustness import adjusted, missing_counts


class BrushTests(unittest.TestCase):
    def test_axes(self):
        r = SimpleNamespace(gene="x", top=15, bottom=115, top_label=1, bottom_label=-3)
        pts = np.array([15, 65, 115])
        np.testing.assert_allclose(value(r, pts), [10, 0.1, 0.001])
        r.gene = "TGFB"
        r.top_label = 0.1
        r.bottom_label = 0
        np.testing.assert_allclose(value(r, pts), [0.1, 0.05, 0])

    def test_pairs(self):
        p = endpoints()
        self.assertEqual(len(p), 13)
        self.assertTrue(all(x.shape == (11, 2) for x in p.values()))

    def test_arm_order(self):
        a = relabelings()
        self.assertEqual(np.unique(a, axis=0).shape, (330, 11))
        y = np.ones((2, 11, 2))
        y[0, 4:, 1] = 2
        result = estimate(y, a)
        np.testing.assert_allclose(result["perm_p"], [1 / 330, 1])
        for key in ["log_ratio", "scaled_change"]:
            np.testing.assert_allclose(result[key], [1, 0])

    def test_unequal_baseline(self):
        x = np.arange(11)
        a = (x >= 4).astype(float)
        y = 3 * x + 4 * a
        self.assertAlmostEqual(adjusted(np.column_stack((x, y)), a[None, :])[0], 4)

    def test_correction(self):
        np.testing.assert_allclose(
            holm([0.23, 0.01, 0.11, 0.12, 0.87]), [0.46, 0.05, 0.44, 0.44, 0.87]
        )
        self.assertAlmostEqual(missing_counts(7, 1).gap.min(), 7 / 9 - 2 / 5)

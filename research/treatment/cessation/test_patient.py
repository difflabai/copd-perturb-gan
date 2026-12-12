"""Small, manually checkable cases for the human comparisons."""

from unittest import TestCase

import numpy as np
import pandas as pd
from scipy.stats import t as tdist

from patient import coefficients, controls, records, unit, weights


class TestPersonWeights(TestCase):
    def test_unpaired(self):
        h = weights(3, 2, 40)
        self.assertEqual(h.shape, (46, 5))
        np.testing.assert_allclose(h[:, :3].sum(1), 1)
        np.testing.assert_allclose(h[:, 3:].sum(1), -1)
        np.testing.assert_allclose(h[0], [1 / 3] * 3 + [-0.5] * 2)
        np.testing.assert_allclose(np.diag(h[1:6]), 0)
        np.testing.assert_allclose(h, weights(3, 2, 40))

    def test_paired(self):
        h = weights(4, 0, 30)
        self.assertEqual(h.shape, (35, 4))
        np.testing.assert_allclose(h.sum(1), 1)
        np.testing.assert_allclose(h[1], [0, 1 / 3, 1 / 3, 1 / 3])
        for n, m in [(1, 0), (2, 1), (5, -1)]:
            with self.assertRaises(ValueError):
                weights(n, m, 3)

    def test_normal(self):
        with self.assertRaises(ValueError):
            unit([[1, 1]])
        with self.assertRaises(ValueError):
            unit([[1, np.nan]])
        np.testing.assert_allclose(
            unit([[1, 4, 7]]), [[-1 / np.sqrt(2), 0, 1 / np.sqrt(2)]]
        )
        arr = np.array(
            [
                [1.0, 1.0, -1.0],
                [1.0, 0.9, -1.0],
                [2.0, 0.8, -1.0],
                [1.0, 1.0, 1.0],
                [1.0, 0.7, 0.0],
            ]
        )
        data = records(["a", "b", "c"], 4, 2, {}, arr, ["b"])
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["percentile"], 1)
        self.assertEqual(data[0]["fraction_positive"], 0.5)
        self.assertEqual(data[0]["leave_min"], 0.8)


class TestAdjusted(TestCase):
    def example(self):
        rng = np.random.default_rng(6)
        n = 31
        x = rng.normal(size=(n, 3))
        y = x[:, 2] * 3 + 5 + rng.normal(size=n)
        c = pd.DataFrame(
            {
                "age": rng.random(n),
                "male": rng.integers(2, size=n),
                "current": rng.integers(2, size=n),
                "pack_years": rng.random(n),
                "fev1_pct": rng.random(n),
                "copd": 1,
            }
        )
        c.loc[:2, "pack_years"] = np.nan
        return x, y, c

    def test_hc3_full_matrix(self):
        x, y, c = self.example()
        for adj in [False, True]:
            b, lo, hi = coefficients(x, y, c, adj)
            z = controls(c, adj)
            self.assertEqual(z.shape[1], 7 if adj else 1)
            for j in range(3):
                a = np.column_stack(
                    [z, (x[:, j] - x[:, j].mean()) / np.std(x[:, j], ddof=1)]
                )
                inv = np.linalg.inv(a.T @ a)
                point = inv @ a.T @ y
                h = np.diag(a @ inv @ a.T)
                res = (y - a @ point) / (1 - h)
                covariance = inv @ a.T @ np.diag(res**2) @ a @ inv
                delta = np.sqrt(covariance[-1, -1]) * tdist.ppf(
                    0.975, len(y) - len(point)
                )
                np.testing.assert_allclose(
                    [b[j], lo[j], hi[j]],
                    point[-1] + np.array([0, -delta, delta]),
                    atol=1e-10,
                )

    def test_identification(self):
        x, y, c = self.example()
        for v in [np.ones_like(x), c[["age"]].values]:
            with self.assertRaises(ValueError):
                coefficients(v, y, c, True)
        c["age"] = c.male
        with self.assertRaises(ValueError):
            coefficients(x, y, c, True)

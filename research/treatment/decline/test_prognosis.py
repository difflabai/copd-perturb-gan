import unittest

import numpy as np

from nested import (
    PENALTIES,
    PRIMARY,
    choose,
    design,
    grid,
    nested,
    permuted,
    splitgrid,
    subsets,
)
from prognosis import null


class ClinicalTest(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(3242)
        self.x = self.rng.normal(size=(60, 82))
        self.c = self.rng.normal(size=(60, 4))
        self.c[1::11, 1] = np.nan
        self.g = np.arange(60) % 4
        self.y = self.x[:, 3] * 7 + self.c[:, 2] * 2 + self.rng.normal(size=60)
        self.tr = np.arange(48)
        self.te = np.arange(48, 60)

    def test_ridge_primal_and_dual(self):
        y = self.rng.normal(size=(48, 3))
        for d in [2, 48, 82]:
            x = self.x[:, :d]
            p, b = grid(x, y, 48, True)
            np.testing.assert_allclose(p[:, 0], 0)
            for j, penalty in enumerate(PENALTIES[1:], 1):
                w = np.linalg.solve(
                    x[:48].T @ x[:48] + d * np.eye(d) * penalty, x[:48].T @ y
                )
                np.testing.assert_allclose(x[48:] @ w, p[:, j], atol=1e-10)
                np.testing.assert_allclose(w[:, 0], b[:, j], atol=1e-10)

    def test_preprocessing_cannot_see_test(self):
        a = design(self.c, 48)
        b = self.c.copy()
        b[48:] = 1e5
        np.testing.assert_array_equal(a[:48], design(b, 48)[:48])
        np.testing.assert_allclose(a[:48, 1:].mean(axis=0), 0, atol=1e-13)

    def test_holdout_outcomes_inaccessible(self):
        def run(y):
            return nested(
                {PRIMARY: self.x}, self.c, y[:, None], self.tr, self.te, self.g, 55
            )

        p, i, b = run(self.y)
        y = self.y.copy()
        y[self.te] = np.nan
        q, j, d = run(y)
        for k in p:
            np.testing.assert_allclose(p[k], q[k])
        for k in i:
            np.testing.assert_array_equal(i[k], j[k])
        np.testing.assert_allclose(b, d)

    def test_slope_identity(self):
        """A change in held RNA with fixed clinical data is projected by the exported slopes."""

        def run(x):
            return splitgrid(
                {PRIMARY: x}, self.c, self.y[:, None], self.tr, self.te, outer=True
            )[0:2]

        p, b = run(self.x)
        x = self.x.copy()
        dx = self.rng.normal(size=(len(self.te), self.x.shape[1]))
        x[self.te] += dx
        q, d = run(x)
        np.testing.assert_allclose(d, b)
        np.testing.assert_allclose(
            (q[PRIMARY] - p[PRIMARY])[:, :, 0], dx @ b, atol=1e-11
        )

    def test_null_not_selected_for_gain(self):
        a = permuted(self.c, self.y, 7)
        np.testing.assert_array_equal(a[:, 0], self.y)
        z = design(self.c, len(self.c))
        yhat = z @ (np.linalg.pinv(z) @ self.y)
        for t in a.T:
            np.testing.assert_allclose(np.sort(t - yhat), np.sort(self.y - yhat))
        _, tail = null({"clinical": a[None], PRIMARY: a[None]}, a)
        self.assertEqual(tail, 1)
        np.testing.assert_array_equal(choose(np.ones((6, 8))), np.zeros(8))
        parts = list(subsets(self.tr, self.g, 417))
        self.assertTrue(set(parts[0][1]) < set(parts[1][1]) < set(self.tr))

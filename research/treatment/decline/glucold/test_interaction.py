"""Check unit, pairing, fitting and uncertainty calculations without patient data."""

import unittest

import numpy as np
import pandas as pd

from clinical import BASE, EXTRA, SEED, design, hc3, missing, permute
from interaction import errors, fit, folds, gain


class Clinical(unittest.TestCase):
    def test_closed_form(self):
        y = np.array([1.0, 2.0, 3.0, 5.0, 6.0, 7.0])
        a = np.repeat([0.0, 1.0], 3)
        z = hc3(np.c_[np.ones(6), a], y)
        self.assertAlmostEqual(z["estimate"], 4)
        self.assertAlmostEqual(z["se"], 1)
        self.assertEqual(
            permute(y, a, np.random.default_rng(2), 1000),
            permute(y, a, np.random.default_rng(2), 1000),
        )

    def test_missing_scenarios(self):
        x = pd.DataFrame(
            {"arm": [0, 0, 0, 1, 1], "to30": [1.0, 1.0, np.nan, 101.0, np.nan]}
        )
        q = missing(x)
        self.assertTrue(np.allclose(q.break_even_active_shift, -120))
        self.assertAlmostEqual(q.contrast[q.active_shift == 0].item(), 100)

    def test_train_only(self):
        x = np.array([[0.0, np.nan, 1.0], [1.0, np.nan, 1.0], [np.nan, np.nan, 1.0]])
        z = np.array([[np.nan, 7.0, 22.0]])
        a, b = design(x, z)
        self.assertEqual(a.shape, (3, 1))
        self.assertEqual(b[0, 0], 0.0)
        np.testing.assert_allclose(a.std(axis=0), [1])

    def test_nested_fraction(self):
        a = np.repeat([0, 1], [20, 22])
        small = list(folds(a, SEED, 0.5))
        total = set()
        for (part, held), (train, test) in zip(small, folds(a, SEED, 1.0), strict=True):
            self.assertTrue(set(part) < set(train))
            np.testing.assert_array_equal(held, test)
            self.assertFalse(set(train) & set(test))
            total.update(test)
        self.assertEqual(total, set(range(len(a))))

    def test_no_modification_or_prognosis(self):
        rng = np.random.default_rng(2)
        a = np.repeat([0.0, 1.0], 20)
        x = rng.normal(size=(40, len(BASE) + len(EXTRA)))
        y = 10 + a * 40.0
        pred = fit(x, a, y, x, a, 0.5)
        np.testing.assert_allclose(pred[:, 1:], np.tile(y[:, None], (1, 5)), atol=1e-8)
        e, paired, _ = errors(x, a, y, repeats=2)
        np.testing.assert_allclose(e[:, :, 1:], 0.0, atol=1.0e-7)
        np.testing.assert_allclose(paired[1:], 0.0, atol=1.0e-7)

    def test_nonconstant_effect(self):
        rng = np.random.default_rng(1)
        a = np.repeat([0.0, 1.0], 100)
        x = rng.normal(size=(200, len(BASE) + len(EXTRA)))
        y = 1000.0 * x[:, 4] * (a - 0.5) + rng.normal(size=len(a))
        e, paired, _ = errors(x, a, y, repeats=4)
        self.assertGreater(gain(np.mean(e**2, axis=(0, 1))), 40)
        self.assertGreater(gain(paired), 40)
        self.assertLess(paired[4], paired[3])


if __name__ == "__main__":
    unittest.main()

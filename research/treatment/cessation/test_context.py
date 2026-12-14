"""Alignment checks use artificial data so that responses remain reserved."""

from unittest import TestCase

import numpy as np
import pandas as pd

from context import cosine, remove_component


class TestContext(TestCase):
    def test_alignment(self):
        v = pd.Series([1.0, 2.0, 3.0, 9.0], index=list("abcd"))
        x = pd.DataFrame(
            [[3.0, 2.0, 1.0], [1.0, 2.0, 3.0], [9.0, 9.0, 9.0]], columns=list("cba")
        )
        old = v.copy()
        saved = x.copy()
        scores, n = cosine(x, v)
        self.assertEqual(n, 3)
        np.testing.assert_allclose(scores, [1, -1, np.nan])
        pd.testing.assert_series_equal(v, old)
        pd.testing.assert_frame_equal(x, saved)
        with self.assertRaises(ValueError):
            cosine(x, v.iloc[:1])
        with self.assertRaises(ValueError):
            cosine(x, pd.concat([v, v]))

    def test_projection(self):
        a = pd.Series([8.0, 6.0, 1.0, 2.0])
        b = pd.Series([5.0, 4.0, 3.0, 1.0])
        z = remove_component(a, b)
        self.assertAlmostEqual(z.sum(), 0)
        self.assertAlmostEqual(z @ b, 0)
        np.testing.assert_allclose(z, remove_component(a + 3 * b, b))
        with self.assertRaises(ValueError):
            remove_component(a, b * 0)
        with self.assertRaises(ValueError):
            remove_component(a, b[::-1])

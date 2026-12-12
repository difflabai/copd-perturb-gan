import unittest

import numpy as np
import pandas as pd

from therapy import cosine, summarize


class TreatmentTests(unittest.TestCase):
    def test_shared_order_and_zeros(self):
        changes = pd.DataFrame(
            {"a": [0.0, -3.0, 4.0], "b": [7.0, 0.0, 0.0]}, index=["missing", "y", "x"]
        )
        weights = pd.DataFrame(
            {(0, 0): [4.0, -3.0, 72.0], (0, 1): [0.0, 0.0, 5.0]}, index=["x", "y", "z"]
        )
        score, n = cosine(changes, weights)
        self.assertEqual(n, 2)
        np.testing.assert_allclose(score, [[1.0, np.nan], [np.nan, np.nan]])
        s, d = summarize({"mean": changes}, {"test": weights})
        self.assertEqual(s.defined.tolist(), [1, 0])
        self.assertEqual(s["first"].tolist(), [1, 0])
        self.assertEqual(len(d), 4)

    def test_omission_has_no_competing_drug(self):
        d = pd.DataFrame({"a": [1.0, 0.0]})
        w = pd.DataFrame({(0, 0): [-0.5, 0.0]})
        s, _ = summarize({"omit_3": d}, {"fixed": w})
        self.assertTrue(s["first"].isna().all())
        self.assertAlmostEqual(s.mean_cosine.iat[0], -1.0)

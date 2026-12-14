import unittest

import numpy as np
import pandas as pd

from transfer import comparison, ranks
from transfer import test_panel as panel_scores


class CrossSystemTests(unittest.TestCase):
    def test_zero_prediction_is_unranked(self):
        z = comparison([1, 1], [0, 0])
        self.assertTrue(np.isnan(z["cosine"]))
        self.assertEqual(z["missing_sign"], 2)
        z = comparison([1, 2, 3], [1, -1, 0])
        self.assertEqual((z["same_sign"], z["opposite"], z["missing_sign"]), (1, 1, 1))
        self.assertAlmostEqual(z["cosine"], -1 / np.sqrt(28))

    def test_ranks(self):
        a = ranks(np.array([np.nan, 0.2, 0.2, -0.3, 0.9]))
        np.testing.assert_allclose(a, [[np.nan, 0], [2.5, 2], [2.5, 2], [4, 1], [1, 1]])

    def test_housekeeping(self):
        d = pd.DataFrame(
            {
                "log_ratio": [1, 2, 1],
                "scaled_change": [0.5, 1, 0.5],
                "separable": [True, True, False],
            },
            index=["a", "b", "c"],
        )
        model = pd.DataFrame(
            {"a": [-2, -1, -2, -3], "b": [0, 0, 0, 0]}, index=["a", "b", "c", "GAPDH"]
        )
        x = panel_scores(d, model)
        self.assertEqual(len(x), (4 + 3) * 2 * 2 * 2)
        self.assertTrue(x.loc[x.compound.eq("b"), "rank"].isna().all())
        np.testing.assert_allclose(x.loc[x.gapdh & x.compound.eq("a"), "cosine"], 1)
        self.assertTrue((x.loc[~x.gapdh & x.compound.eq("a"), "cosine"] < 0).all())

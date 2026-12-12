import unittest

import numpy as np
import pandas as pd

from ranks import compare, scores
from states import transfer


class Ranks(unittest.TestCase):
    def test_cutoff_ties(self):
        s = pd.Series(1.0, index=[f"G{i:04d}" for i in range(1002)])
        s.iloc[0] = -5
        v = scores(s)
        self.assertEqual(tuple(v.iloc[[0, 1, -2, -1]]), (0, 1000, 1, 0))

    def test_transfer(self):
        source = pd.DataFrame({"x": [2, 8, 3], "y": [5, 3, 2]}, index=["c", "a", "b"])
        template = pd.Series([0.5, 0.3, 0.7, 0.8], index=["a", "b", "c", "d"])
        t = transfer(template, source)
        self.assertEqual(t.x.tolist(), [0.7, 0.5, 0.3])
        self.assertEqual(t.y.tolist(), [0.5, 0.3, 0.7])

    def test_change(self):
        x = pd.Series([2.0, 1.0, 0.0, 0.0])
        y = pd.Series([2.0, 0.0, 1.0, 0.0])
        z = pd.Series([2.0, 0.0, 0.0, 1.0])
        self.assertEqual(compare(x, x, x, y)["relative_mse"], 1.0)
        self.assertTrue(np.isnan(compare(x, x, x, y)["cosine"]))
        self.assertEqual(compare(x, y, x, y)["relative_mse"], 0.0)
        self.assertEqual(compare(x, y, x, y)["shared"], 1)
        self.assertEqual(compare(x, z, x, y)["shared"], 0)
        self.assertEqual(compare(y, x, x, y)["relative_mse"], 4.0)

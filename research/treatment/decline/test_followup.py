import unittest

import numpy as np
import pandas as pd

from biopsy import adjust, contrast, evaluate, groups, holm, randomization
from nested import PRIMARY, splitgrid
from reduction import compute


class TransferTests(unittest.TestCase):
    def test_paired(self):
        y = np.ones(11)
        b = y.astype(bool)
        self.assertEqual(randomization(b, y, np.random.default_rng(77)), 2 / (2**11))
        np.testing.assert_allclose(contrast(b) @ y, 1)

    def test_groups(self):
        m = pd.DataFrame(
            {
                "id": [1, 1, 2, 2, 3, 4, 4],
                "month": [0, 6, 6, 0, 0, 6, 0],
                "arm": [3, 3, 1, 1, 1, 2, 2],
            }
        )
        x = pd.DataFrame({"v": [1, 2, 3, 1, 1, 2, 8]})
        start, d, b, a, r = groups(m, x, 0, 6, [3], [1])
        np.testing.assert_array_equal(start.v, [1, 1])
        np.testing.assert_array_equal(d.v, [1, 2])
        np.testing.assert_array_equal(b, [False, True])
        self.assertEqual((a, r), (1, 0))
        self.assertEqual(contrast(b) @ d.v, 1)

    def test_baseline_and_gene(self):
        x = np.arange(12)
        b = x % 2 == 0
        y = x * 2 + b * 4.0
        self.assertAlmostEqual(adjust(b, x, y), 4.0)
        a = pd.DataFrame({"big": x, "small": 1 - x})
        d = pd.DataFrame({"small": np.ones(12), "big": y})
        w = pd.Series([0.2, 1.0], index=["small", "big"])
        result, details = evaluate((a, d, b, 0, 0), w, 83)
        self.assertAlmostEqual(result["without_largest"], 0.0)
        self.assertEqual(details[0]["gene"], "big")
        self.assertAlmostEqual(result["adjusted"] * result["initial_scale"], 4.0)
        np.testing.assert_allclose(holm([0.1, 0.05, 0.07, 0.8]), [0.21, 0.2, 0.21, 0.8])

    def test_masked_top100(self):
        rng = np.random.default_rng(127)
        x = rng.normal(size=(53, 372))
        y = rng.normal(size=(53, 4))
        c = rng.normal(size=(53, 5))
        tr = np.arange(40)
        te = np.arange(40, 53)
        y[te] = np.nan
        a, (g, b), _ = compute(x, c, y, tr, te, True)
        for j in range(4):
            out, _, _ = splitgrid({PRIMARY: x}, c, y[:, [j]], tr, te)
            np.testing.assert_allclose(a[:, :, j], out["top100"][:, :, 0], atol=1e-10)
        self.assertEqual(len(g), 100)
        self.assertEqual((b[:, 2] != 0).sum(), 100)

"""Protect chemical independence, dose identity and within-training preprocessing."""

import unittest

import numpy as np
import pandas as pd

from enrol import component_labels, loaded, split
from forecast import (
    FULL,
    MAIN,
    bits_kernel,
    centered,
    curve,
    predict,
    regression,
    threshold,
)
from responses import average, opposition, partition, standard


def toy(n=12):
    t = pd.DataFrame(
        {
            "family": [f"g{i:03}" for i in range(n)],
            "name": [f"drug{i}" for i in range(n)],
            "smiles": ["CC(C)CO"] * n,
            "key": [f"k{i:03}" for i in range(n)],
            "test": [False] * (n - 3) + [True] * 3,
        }
    )
    rng = np.random.default_rng(119)
    features = {
        "fingerprint": rng.integers(0, 2, size=(n, 128)),
        "chemberta": rng.normal(size=(n, 8)),
        "assay": rng.normal(size=(3, n, 9)),
        "separate": rng.normal(size=(n, 16)),
        "direct": rng.normal(size=(n, 16)),
        "prefix": rng.normal(size=(n, 16)),
    }
    return (
        t,
        features,
        np.arange(n - 3),
        np.arange(n - 3, n),
        rng.normal(size=(n - 3, 11)),
    )


class Chemistry(unittest.TestCase):
    def test_stereo_and_scaffold(self):
        p = [
            "N[C@H](C)C(=O)O",
            "N[C@@H](C)C(=O)O",
            "c1ccc2ccccc2c1",
            "Nc1ccc2ccccc2c1",
            "CCCC",
        ]
        groups = component_labels(p)
        self.assertEqual(len(set(groups)), 3)
        self.assertEqual(groups[0], groups[1])
        self.assertEqual(groups[2], groups[3])

    def test_seen_scaffold(self):
        t = pd.DataFrame(
            {
                "parent": ["C1CCCCC1C1CCCCC1", "C1CCCCC1C1CCCCC1O", "CCN"],
                "key": ["a", "b", "c"],
                "prior_rna": [False, True, False],
                "prior_tau": [False, False, True],
            }
        )
        z = split(t)
        self.assertTrue(z.seen.all())
        self.assertFalse(z.test.any())

    def test_holdout_totals(self):
        frames = partition(False)
        tests = set()
        families = set()
        for d, n in {"copd": 256, "osteo": 109, "alz": 78}.items():
            t = loaded(d)
            self.assertEqual(t.test.sum(), n)
            self.assertTrue(set(frames[d].key) == set(t[~t.test].key))
            self.assertEqual(set(frames[d].use), {"target"})
            tests.update(t[t.test].key)
            families.update(t[t.test].family)
        self.assertEqual((len(tests), len(families)), (302, 284))

    def test_prioritization_ties(self):
        t, f, tr, te, y = toy()
        t.loc[te[0], "family"] = t.iloc[tr[0]].family
        with self.assertRaises(ValueError):
            predict(f, t, tr, te, y)

    def test_learning_curve_is_nested(self):
        t = toy()[0]
        self.assertLess(set(curve(t, 0.25)), set(curve(t, 0.5)))
        self.assertLess(set(curve(t, 0.5)), set(curve(t, 1)))
        self.assertEqual(set(curve(t, 1)), set(t[~t.test].index))

    def test_tanimoto(self):
        x = np.array([[1, 1, 0], [1, 0, 1], [0, 0, 0]], dtype=np.uint8)
        np.testing.assert_allclose(
            bits_kernel(x), [[1, 1 / 3, 0], [1 / 3, 1, 0], [0, 0, 0]]
        )

    def test_response_order_and_missing(self):
        z = pd.DataFrame(
            [[1.0, 2, 3], [3, 2, 1], [3, np.nan, 2], [1, 2, 3], [1, 1, 1], [2, 2, 2]],
            index=list("abcdef"),
        )
        info = pd.DataFrame(
            {
                "key": ["X", "A", "X", "C", "B", "A"],
                "sig_id": list("abcdef"),
                "use": ["target"] * 5 + ["lower"],
            }
        )
        a = average(z, info, ["C", "X", "A", "D", "B"], "target")
        np.testing.assert_array_equal(a[[0, 2]], standard(z.iloc[[3, 1]]))
        self.assertTrue(np.isnan(a[[1, 3, 4]]).all())

    def test_unit_mean(self):
        t, f, tr, te, y = toy()
        q = regression(bits_kernel(f["fingerprint"]), tr, te, np.ones_like(y))
        np.testing.assert_allclose(q, 1)
        with self.assertRaises(ValueError):
            regression(bits_kernel(f["fingerprint"]), tr, te, np.zeros((len(t), 11)))

    def test_center_training(self):
        a = np.arange(12).reshape(4, 3)
        before = centered(a, [0, 1, 2])
        a[-1] *= 500
        np.testing.assert_array_equal(before[:3], centered(a, [0, 1, 2])[:3])

    def test_frozen_test_inputs(self):
        t, f, tr, te, y = toy()
        a = predict(f, t, tr, te, y)
        self.assertEqual(set(a), set(FULL))
        t.loc[te[-1], "name"] = "unseen-only"
        for v in f.values():
            v[..., te[-1], :] *= 0
        b = predict(f, t, tr, te, y)
        for key in a:
            np.testing.assert_allclose(a[key][:-1], b[key][:-1])
        self.assertGreater(np.linalg.norm(a[MAIN][-1] - b[MAIN][-1]), 0)

    def test_score_sign_and_threshold(self):
        y = np.array([[1, 2, 3, 100], [3, 2, 1, 50], [1, 1, 1, 36]])
        axis = np.array([1, 2, 3, np.nan])
        np.testing.assert_allclose(opposition(y, axis), [-1, 1, 0])
        self.assertEqual(threshold(np.zeros(30)), 0.05)
        self.assertAlmostEqual(threshold(np.arange(11) / 10), 0.90)


if __name__ == "__main__":
    unittest.main()

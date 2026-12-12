"""End-to-end negatives for the paired classifier and exact reference-label test."""

import itertools
import unittest

import numpy as np

from normalize import score_null
from orientation import classify, fingerprint
from read_cel import cel


class Checks(unittest.TestCase):
    def test_holm_order(self):
        from exogenous import holm

        # Adjustment must be monotonic in raw values, handle ties and
        # preserve input order.
        p = [0.3, 0.03, 0.01, 0.01, 0.95, 0.95]
        np.testing.assert_allclose(holm(p), [0.9, 0.12, 0.06, 0.06, 1.0, 1.0])

    def test_bad_array(self):
        with self.assertRaises(ValueError):
            cel(bytes(100))

    def test_identical_directions(self):
        s = classify(np.ones((8, 3)))
        self.assertEqual((s["hits"], s["tail"], s["hit_tail"]), (8, 2, 2))
        self.assertAlmostEqual(s["cosine"], 1)

    def test_orthogonal(self):
        s = classify(np.eye(8))
        self.assertEqual((s["hits"], s["tail"], s["hit_tail"]), (4, 256, 256))

    def test_pair_alignment(self):
        s = fingerprint(np.eye(8), np.eye(8))
        self.assertEqual((s["correct_nearest"], s["reference_ge"]), (8, 1))
        self.assertEqual(fingerprint(np.eye(8), np.eye(8)[::-1])["correct_nearest"], 0)

    def test_label_flip(self):
        rng = np.random.default_rng(1093)
        z = rng.normal(size=(12, 31))
        y = rng.normal(size=(2, 31))
        obs = score_null(z, y)
        raw = []
        for group in itertools.combinations(range(12), 6):
            choose = np.isin(np.arange(12), group)
            diff = z[choose].mean(0) - z[~choose].mean(0)
            raw.append(
                np.mean((y @ diff) / (np.linalg.norm(y, axis=1) * np.linalg.norm(diff)))
            )
        self.assertEqual(obs["tail"], sum(v >= raw[0] - 1e-10 for v in raw))
        self.assertAlmostEqual(obs["cosine"], raw[0])
        self.assertAlmostEqual(obs["ceiling"], max(raw))


if __name__ == "__main__":
    unittest.main()

"""Safety checks for matching, leakage and finite-population sampling."""

import math
import unittest

import numpy as np
import pandas as pd

import paired_model as m
import target_check as t
import validate as v


class Pairing(unittest.TestCase):
    def test_inner_and_outer(self):
        self.assertCountEqual(sum(m.HOLD, ()), m.SUBJECTS)
        for f in range(4):
            previous = set()
            for n in m.SIZES:
                train, test = m.split(f, n)
                self.assertTrue(set(train).isdisjoint(test))
                self.assertTrue(previous <= set(train))
                previous = set(train)
                if n == 12:
                    self.assertEqual(len(train) + len(test), len(m.SUBJECTS))
                else:
                    self.assertEqual((train < 6).sum(), n // 2)
                    self.assertEqual((train >= 6).sum(), n // 2)

    def test_training_preprocessing_ignores_every_unused_donor(self):
        rng = np.random.default_rng(46)
        x = pd.DataFrame(
            rng.normal(size=(24, 300)),
            columns=["FOXJ1"] + [f"test_{i}" for i in range(299)],
        )
        for f, n in [(0, 12), (1, 6), (3, 8)]:
            a = m.build(x, f, n)
            # Keep the same memory layout for bitwise comparisons of LAPACK output.
            changed = pd.DataFrame(x.to_numpy().copy(order="K"), columns=x.columns)
            idx = a.space.test
            changed.iloc[np.r_[idx, idx + 12]] = 1000.0
            b = m.build(changed, f, n)
            self.assertEqual(a.space.signature(), b.space.signature())
            for name in ("direct", "features", "loadings", "mean", "ridge", "marker"):
                np.testing.assert_array_equal(getattr(a, name), getattr(b, name))
            original = x.iloc[a.train + 12].values - x.iloc[a.train].values
            np.testing.assert_allclose(a.direct, original.mean(axis=0))

    def test_orientation(self):
        self.assertEqual(
            v.agreement(np.array([3.0, 0]), np.array([-1.0, 0])), (-1.0, -1.0, 0.0)
        )
        self.assertEqual(v.agreement(np.zeros(2), np.ones(2)), (0.0, 0.0, 0.5))

    def test_detection_without_replacement(self):
        cases = [
            (n, k, s) for n in range(1, 14) for k in range(n + 1) for s in range(n + 1)
        ]
        expected = [1 - math.comb(n - k, s) / math.comb(n, s) for n, k, s in cases]
        np.testing.assert_allclose(t.detection(*zip(*cases)), expected, atol=1e-13)
        for bad in [(2, 3, 1), (2, 1, 3), (2, 0, -1), (0, 0, 0), (6, 1.1, 1)]:
            with self.assertRaises(AssertionError):
                t.detection(*bad)

    def test_two_measurements_per_donor(self):
        z = pd.read_csv(m.HERE / "depth.csv")
        self.assertFalse(z.duplicated(["study", "gene", "donor"]).any())
        data = z.query("gene == 'EPHX2' and group == 'COPD'")
        for side in ["basal", "ciliated"]:
            np.testing.assert_allclose(
                data[side + "_cp10k"],
                10000 * data[side + "_reads"] / data[side + "_depth"],
            )
            np.testing.assert_allclose(
                data[side + "_prevalence"], data[side + "_positive"] / data[side + "_n"]
            )
            np.testing.assert_allclose(
                data[side + "_count_match"],
                t.detection(
                    data[side + "_depth"], data[side + "_reads"], data.min_depth
                ),
            )
            np.testing.assert_allclose(
                data[side + "_cell_match"],
                t.detection(data[side + "_n"], data[side + "_positive"], data.min_n),
            )
        self.assertEqual(len(data), 12)

    def test_decision_is_conjunctive(self):
        s = pd.read_csv(m.HERE / "depth_summary.csv")
        a = pd.read_csv(m.HERE / "arrays.csv")
        got = t.decide(s, a)
        self.assertEqual(
            got,
            pd.read_csv(m.HERE / "decision.csv").set_index("condition").met.to_dict(),
        )
        self.assertFalse(all(got.values()))
        self.assertTrue(got["rustam_ge4_of5"])
        self.assertFalse(got["positive_mean_equal_cells_both"])


if __name__ == "__main__":
    unittest.main()

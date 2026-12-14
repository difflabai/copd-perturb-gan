"""Unit checks for selectivity, connected components and resampling."""

import unittest

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score

from assessment import weighted_ap
from chemistry import identity, split
from predict import groups, success
from unmask import intervals


class Screening(unittest.TestCase):
    def test_joint(self):
        checks = [[50, 1500], [50, 2500], [30, 1500], [51, 3000], [1, 1499]]
        np.testing.assert_array_equal(
            success(np.log10(checks)), [False, True, True, False, False]
        )

    def test_salt_and_stereochemistry(self):
        self.assertEqual(identity("CCN")[0], identity("CC[NH3+].[Cl-]")[0])
        self.assertEqual(identity("CC[C@H](O)C")[0], identity("CC[C@@H](O)C")[0])

    def test_eligibility(self):
        d = pd.DataFrame(
            [
                {
                    "key": k,
                    "year": y,
                    "isoform": iso,
                    "paper": k + str(y),
                    "relation": "=",
                }
                for k, y in [("a", 2018), ("b", 2022), ("c", 2022), ("d", 2023)]
                for iso in [1, 6]
            ]
        )
        a, b = split(d, {"a", "c"}, pd.DataFrame({"key": ["d"]}))
        self.assertEqual(set(a.key), {"a"})
        self.assertEqual(set(b.key), {"b"})

    def test_limits(self):
        rows = [
            ["a", "p", 1, ">", 2500],
            ["a", "p", 6, "<", 50],
            ["b", "p", 6, ">", 1],
            ["b", "p", 1, ">", 20000],
            ["c", "p", 6, "=", 5],
            ["c", "q", 1, "=", 9000],
            ["d", "p", 6, "=", 5],
            ["d", "p", 1, "<", 4000],
        ]
        table = pd.DataFrame(
            rows, columns=["key", "paper", "isoform", "relation", "nm"]
        )
        v = intervals(table)
        self.assertEqual(v.clears_pair.tolist(), [True, False, False])
        self.assertFalse(v.covers_I.any())

    def test_cluster(self):
        sims = np.array(
            [
                [1, 0.6, 0.5, 0.4],
                [0.6, 1, 0.61, 0.41],
                [0.5, 0.61, 1, 0.5],
                [0.4, 0.41, 0.5, 1],
            ]
        )
        np.testing.assert_array_equal(groups(sims), [0, 0, 0, 1])

    def test_cluster_weights_and_ties(self):
        rng = np.random.default_rng(2)
        x = rng.integers(0, 4, 50)
        y = rng.integers(0, 2, 50)
        w = rng.integers(0, 3, (12, 50))
        np.testing.assert_allclose(
            weighted_ap(y, x, w),
            [average_precision_score(np.repeat(y, k), np.repeat(x, k)) for k in w],
        )


if __name__ == "__main__":
    unittest.main()

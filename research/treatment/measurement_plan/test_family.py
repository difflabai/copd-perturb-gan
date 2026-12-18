"""Regression checks for cross-fitting and shared-family inference."""

import unittest

import numpy as np
import pandas as pd

import family_check as fc
from family_fit import MODELS, SPLITS, split


def example():
    # In one panel only the first three drugs can be compared to each other.
    a = pd.DataFrame(
        {
            "panel": ["x"] * 4,
            "fold": [0, 0, 0, 1],
            "key": list("abcd"),
            "family": list("ABCD"),
            "low": 0.1,
            "high": 1.0,
            "minimum": [0.9, 0.2, 0.2, 1.0],
            "hit": [True, False, False, True],
        }
    )
    for m in MODELS:
        a[m] = [0.2, 0.2, 0.1, 0.15]
    return a


class FamilyTest(unittest.TestCase):
    def test_calibration_excludes_every_test_compound(self):
        a = pd.DataFrame(
            {
                "pert_dose": 10,
                "key": list("abcdef"),
                "family": list("AABCDE"),
                "fold": [0, 0, 1, 2, 3, 4],
                "direct": 0.02,
                "separate": 0.1,
            }
        )
        a.loc[a.fold == 0, ["direct", "separate"]] = 10
        cuts = fc.cutoff(a, 0)
        self.assertEqual(cuts["compounds"], 4)
        self.assertEqual(cuts["direct_cut"], 0.05)
        self.assertEqual(cuts["generated_cut"], 0.1)
        self.assertGreater(fc.cutoff(a, 1)["direct_cut"], 1.0)
        a.loc[0, "fold"] = 1
        with self.assertRaises(ValueError):
            fc.cutoff(a, 0)

    def test_shared_fold_ties_and_single_hit(self):
        p = fc.matched_pairs(example())
        self.assertEqual(len(p), 3)
        self.assertFalse(p.second.eq("d").any())
        r = fc.details(p, None)[0]
        self.assertEqual(
            (r["usable"], r["single"], r["found_single"], r["accuracy"]),
            (2, 2, 1.5, 0.75),
        )
        single = p[p.order == 0]
        self.assertTrue(
            np.isnan(fc.accuracy(single, pd.Index(list("ABC")), np.ones((2, 3)))).all()
        )

    def test_reject_mismatched_and_related(self):
        for col, value in [("family", "B"), ("high", 2.0)]:
            a = example()
            a.loc[0, col] = value
            with self.assertRaises(ValueError):
                fc.matched_pairs(a)
        a = example()
        a.loc[0, "hit"] = False
        a.loc[1, "hit"] = True
        with self.assertRaises(ValueError):
            fc.matched_pairs(a)

    def test_duplicate_panel_does_not_add_families(self):
        a = example()
        x = pd.concat([a, a.assign(panel="y")], ignore_index=True)
        ids, m = fc.draws(x, 100)
        self.assertEqual(ids, list("ABCD"))
        np.testing.assert_array_equal(m, fc.draws(a, 100)[1])
        self.assertTrue((m[:, :3].sum(axis=1) == 3).all())
        self.assertTrue((m[:, 3] == 1).all())
        stats = fc.accuracy(
            fc.matched_pairs(a),
            pd.Index(ids),
            np.array([[1, 2, 0, 1], [2, 0, 1, 1], [0, 3, 0, 1]]),
        )
        np.testing.assert_allclose(stats[:, 0], [0.75, 0.5, 1, np.nan])
        self.assertTrue(np.isnan(fc.weighted([stats, stats], [1, 3])[-1]).all())

    def test_inner_split(self):
        x = [f"family-{i}" for i in range(27)]
        for j in SPLITS:
            seq = split("copd", j, x + x)
            self.assertEqual(seq, split("copd", j, reversed(x)))
            self.assertEqual(sorted(seq), sorted(x))
            self.assertNotEqual(seq, split("alz", j, x))

    def test_strict_gains(self):
        x = np.full((11, len(MODELS)), 0.5)
        x[:, MODELS.index(fc.SEEDS[0])] = 0.56
        x[:, MODELS.index(fc.SEEDS[1])] = 0.54
        x[1:, MODELS.index("Mean")] = 0.57
        g = pd.DataFrame(fc.delta_table(x, {})).set_index(["method", "reference"])
        self.assertTrue(g.at[(fc.SEEDS[0], "Median"), "passes"])
        self.assertFalse(g.at[(fc.SEEDS[0], "Mean"), "passes"])
        self.assertFalse(g.at[(fc.SEEDS[1], "Median"), "passes"])


if __name__ == "__main__":
    unittest.main()

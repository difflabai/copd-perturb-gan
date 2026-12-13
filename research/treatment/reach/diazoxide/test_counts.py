"""Test dose selection, donor counting and molecule-level downsampling."""

import unittest
from itertools import combinations

import numpy as np
import pandas as pd
from cell_counts import GENES, aggregate
from channels import both, coincidence, pair_agreement, summary


class Detection(unittest.TestCase):
    def test_peak_changes_both_rna_levels(self):
        from series import concentrations, prior

        table = concentrations(prior())
        self.assertEqual(table.both_pass.tolist(), [True, False, True, True])
        np.testing.assert_allclose(
            table.free_limit[:3], [4.34, 583 / 230.7, 499 / 230.7]
        )
        np.testing.assert_allclose(table.high[:3], [3.33333, 2.30769, 1.11111])
        np.testing.assert_allclose(table.low[:3], [1.11111, 1.11111, 0.37037])
        self.assertTrue((table.low <= table.high / 2).all())
        self.assertTrue((table.high <= table.free_limit).all())

    def test_coincidences_preserve_margins(self):
        e, p = coincidence([3, 4], [1, 2], [2, 1])
        self.assertAlmostEqual(e, 2 / 3 + 2 / 4)
        self.assertAlmostEqual(p, 1 / 3 * 2 / 4)
        self.assertEqual(coincidence([6], [0], [4]), (0, 1))
        self.assertEqual(coincidence([4], [1], [4]), (1, 0))
        with self.assertRaises(ValueError):
            coincidence([10], [11], [0])

    def test_sampling(self):
        values = [0, 0, 0, 0, 1, 1, 2, 2, 2]
        for size in range(len(values) + 1):
            draws = list(combinations(values, size))
            fraction = sum({1, 2}.issubset(s) for s in draws) / len(draws)
            self.assertAlmostEqual(both(len(values), 2, 3, size), fraction)
        self.assertEqual(both(12, 0, 3, 7), 0.0)
        with self.assertRaises(ValueError):
            both(2, 1, 3, 2)

    def test_aggregate_detection_is_not_colocalization(self):
        m = pd.DataFrame(
            {
                "donor": "d",
                "smoke": "no",
                "group": "Control",
                "type": ["Ciliated"] * 20 + ["Pericyte"] * 20,
            }
        )
        x = pd.DataFrame(np.zeros((40, len(GENES)), int), columns=GENES)
        x.loc[[0, 20], "KCNJ8"] = 1
        x.loc[[1, 20], "ABCC9"] = 1
        a = aggregate(m, np.repeat(10, 40), x).assign(study="S")
        self.assertEqual(a.ABCC9_KCNJ8.tolist(), [0, 1])
        result = summary(a)
        z = result[(result.minimum == 20) & result.pair.eq("ABCC9_KCNJ8")]
        self.assertEqual(z.aggregates.tolist(), [1, 1])
        self.assertEqual(z.people_same_cell.tolist(), [0, 1])
        ps = pair_agreement(a).set_index("pair")
        self.assertAlmostEqual(ps.loc["ABCC9_KCNJ8", "ciliated_matched"], 1.0)
        self.assertEqual(ps.loc["ABCC9_KCNJ8", "depth"], 200)

    def test_overcount_rejected(self):
        m = pd.DataFrame(
            {"donor": ["d"], "smoke": "yes", "group": "COPD", "type": "Ciliated"}
        )
        x = pd.DataFrame(np.ones((1, len(GENES)), int), columns=GENES)
        with self.assertRaises(ValueError):
            aggregate(m, np.ones(1), x)

    def test_one_record_per_donor(self):
        data = pd.DataFrame(
            {
                "study": ["a", "a"],
                "donor": ["one", "one"],
                "type": ["Ciliated", "Ciliated"],
            }
        )
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            summary(data)


if __name__ == "__main__":
    unittest.main()

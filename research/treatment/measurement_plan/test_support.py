"""Coverage is not an observed result."""

import unittest

import numpy as np
import pandas as pd

from common import PINS, load
from gemma_rank import METHODS
from support_inputs import NEAR, OUT, PLAN, options
from support_score import NO_LINE, infer


class Coverage(unittest.TestCase):
    def test_levels_too_close_keep_one(self):
        x = pd.DataFrame(
            {
                "key": "a",
                "line": ["x", "x", "y", "y", "x", "x"],
                "pert_dose": [2] * 4 + [3, 3],
                "rna_plate": list("abcdef"),
            }
        )
        g = pd.DataFrame([{"key": "a", "plan_low": 2, "plan_high": 3}])
        rows, _ = options(x, g, set(), {})
        self.assertEqual(rows.at_one_uM.item(), 2)
        self.assertEqual(rows.references_at_one.item(), 2)
        self.assertEqual(rows.plan_shared_lines.item(), 1)
        self.assertFalse(rows.span_2.item())
        same, _ = options(x, g, set(), {"a": 3})
        self.assertEqual(same.at_one_uM.item(), 3)

    def test_disjoint_check_fails_if_it_could_recover_pair(self):
        x = pd.DataFrame(
            {
                "key": "a",
                "line": ["x", "x", "y", "y"],
                "pert_dose": [1, 1, 2, 2],
                "rna_plate": list("abcd"),
            }
        )
        g = pd.DataFrame([{"key": "a", "plan_low": 1, "plan_high": 2}])
        with self.assertRaisesRegex(ValueError, "disjoint"):
            options(x, g, set(), {})

    def test_forbid_training_family_and_test_label(self):
        x = pd.DataFrame(
            {"fold": [0, 1, -1], "family": list("abc"), "label": [2.0, 3.0, np.nan]}
        )
        for q in [
            pd.DataFrame([{"family": "b"}]),
            pd.DataFrame([{"family": "d", "label": 7}]),
        ]:
            with self.assertRaisesRegex(ValueError, "Leaking"):
                infer(x, {}, q, {})

    def test_nearby_plans_and_missing_scores(self):
        frames = lambda name: pd.concat(
            [load(OUT / d / (name + ".csv")) for d in PINS], ignore_index=True
        )
        plans = frames("plan")
        one = frames("extra")
        actual = plans[plans.comparison.eq(PLAN)]
        self.assertEqual(len(actual), 64)
        self.assertEqual(len(plans[plans.comparison.eq(NEAR)]), 6)
        self.assertEqual(
            actual[actual.n.notna()].name.tolist(), ["imatinib", "imatinib"]
        )
        self.assertTrue(plans[NO_LINE].notna().all().all())
        for k in set(METHODS) - set(NO_LINE):
            self.assertTrue(plans[k].notna().equals(plans.n.notna()))
        self.assertEqual(plans.target_plates.sum(), 0)
        self.assertTrue(one[METHODS].notna().all().all())
        self.assertEqual(len(one), 59)
        self.assertEqual(one.target_plates.value_counts().to_dict(), {0: 39, 1: 20})
        self.assertEqual(one.single_direct_above.isna().sum(), 39)
        self.assertTrue(one.single_direct_above.dropna().eq(False).all())
        self.assertTrue(one.single_generated_above.dropna().eq(False).all())
        b = plans[plans.name.eq("baricitinib")].groupby("comparison").pert_dose.min()
        self.assertNotEqual(b[PLAN], b[NEAR])
        self.assertAlmostEqual(b[PLAN] / b[NEAR], 1.0, places=5)


if __name__ == "__main__":
    unittest.main()

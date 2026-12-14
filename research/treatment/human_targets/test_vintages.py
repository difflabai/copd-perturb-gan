import unittest

import pandas as pd

from vintages import CARDIAC, counts, measure


class Tests(unittest.TestCase):
    def setUp(self):
        self.x = pd.DataFrame(
            {"target": list("ABCDEF"), "gene": list("abcdef"), "lead": [False] * 6}
        )
        for k in ["change_direct", "change_separate", "change_conditional", "google"]:
            self.x[k] = 0.0
        self.labels = pd.Series(list("abcdzf"), index=list("ABCDEF"))
        self.t = pd.DataFrame(
            {
                "targetId": list("ABCDEF"),
                "score": [0.5, 0.8, 0.95, 0.3, 0.8, 0.79],
                "studyId": ["control", CARDIAC, CARDIAC, "other", "other", "same"],
                "variantId": ["a", "b", "c", "d", "e", "f"],
                "narrow_label": [True, False, False, True, True, True],
            }
        )
        self.a = pd.concat([self.t, self.t.iloc[[0]].assign(targetId="C", score=0.6)])
        self.b = self.a[~self.a.targetId.eq("A")].copy()
        self.b.loc[self.b.targetId.eq("D"), "score"] = 0.6
        self.b.loc[self.b.targetId.eq("F"), "variantId"] = "q"

    def test_filtered(self):
        h = measure("copd", self.x, self.a, self.b, self.labels).set_index("target")
        self.assertEqual(h.loc["B", "sep_filtered"], 0)
        self.assertEqual(h.loc["C", "sep_filtered"], 0.6)
        self.assertTrue(h.loc["C", "both_5"])
        self.assertFalse(h.loc["A", "both_5"])
        self.assertFalse(h.loc["E", "both_5"])
        self.assertEqual(h.shared_studies_5["F"], 1)
        self.assertEqual(h.shared_variants_5["F"], 0)
        self.assertFalse(h.both_8.any())
        self.assertEqual(h.shared_variants_8["C"], 0)
        z = counts(h).query("scope=='narrow' and threshold==0.5").iloc[0]
        self.assertEqual(
            [z.sep, z.dec, z.shared, z.shared_same_name, z.shared_study],
            [4, 4, 3, 2, 2],
        )

    def test_other_traits(self):
        h = measure("alz", self.x, self.a, self.b, self.labels)
        self.assertTrue(h.sep_filtered.eq(h.sep_all).all())
        self.assertTrue(h.dec_filtered.eq(h.dec_all).all())

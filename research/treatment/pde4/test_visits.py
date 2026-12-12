"""Synthetic specimen checks. No expression measurements."""

import unittest

import pandas as pd

from visits import DOSES, PL, POST, PRE, check_source, clean, samples


class MetadataTest(unittest.TestCase):
    def setUp(self):
        self.d = pd.DataFrame(
            [("a", "66", t, p, "Sputum") for t in [DOSES[0], PL] for p in [POST, PRE]],
            columns=["person", "age", "treatment", "period", "tissue"],
            index=["a", "u", "b", "v"],
        )

    def test_exact(self):
        d, audit = clean(self.d)
        self.assertEqual(audit["excluded_arrays"], 0)
        row = samples(d, "Sputum", DOSES[0]).loc["a"]
        self.assertTrue(row.strict)
        self.assertEqual(row.ua, ("u",))
        self.assertEqual(row.ub, ("v",))

    def test_alternatives(self):
        d = self.d.drop("u").copy()
        d.loc["x"] = ["a", "66", DOSES[1], PRE, "Sputum"]
        y = samples(d, "Sputum", DOSES[0]).loc["a"]
        self.assertFalse(y.strict)
        self.assertTrue(y.any_pre)
        self.assertEqual(y.ua, ("v", "x"))
        self.assertEqual(y.ub, ("v",))
        z = samples(d.drop(["v", "x"]), "Sputum", DOSES[0]).loc["a"]
        self.assertFalse(z.any_pre)
        self.assertEqual(z.ua, ())

    def test_disagreement(self):
        self.d.loc["a", "age"] = "70"
        self.assertEqual(len(clean(self.d)[0]), 0)
        self.d.loc["a", "age"] = "66"
        self.d.loc["repeat"] = self.d.loc["u"]
        self.assertEqual(len(clean(self.d)[0]), 0)
        with self.assertRaises(ValueError):
            samples(self.d, "Sputum", DOSES[0])

    def test_fields(self):
        self.assertEqual(
            check_source(
                self.d,
                [
                    "Sputum",
                    "High dose_Pre-dose_Sputum",
                    "NA_NA_Sputum",
                    "Placebo_NA_Sputum",
                ],
            ).tolist(),
            [False, True, False, False],
        )
        with self.assertRaises(ValueError):
            check_source(self.d, ["Placebo_NA_Sputum"] * 4)


if __name__ == "__main__":
    unittest.main()

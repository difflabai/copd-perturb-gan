"""Regression checks for the original denominator, exclusions and cost arithmetic."""

import unittest

import numpy as np
import pandas as pd
from rdkit import Chem

import display
from enzyme import judge
from pairs import fresh, next_measurement, table
from salts import fragment
from source import entries, read
from tradeoff import coverage, scenarios


class TestSources(unittest.TestCase):
    def test_donor_totals(self):
        a = table()
        self.assertEqual(len(a), 1277)
        self.assertEqual(set(entries().donor1_row) & set(entries().donor2a_row), set())
        self.assertEqual(
            (a.both.sum(), a.either.sum(), a.both_low.sum(), a.either_low.sum()),
            (13, 15, 44, 57),
        )
        self.assertEqual(a.repurchase_increased_growth.notna().sum(), 15)
        self.assertEqual(a.increased_bronchosphere_area.isna().sum(), 1271)
        self.assertEqual(a[a.both].repurchase_increased_growth.sum(), 7)

    def test_identity(self):
        t, c = coverage()
        x = c.set_index("panel")
        self.assertEqual(x.loc["current", "n"], 913)
        self.assertEqual(x.loc["retained", "n"] + x.loc["new", "n"], 913)
        self.assertEqual(x.loc["previous labels", "n"], 691)
        self.assertEqual(x.loc["near", "n"], 817)
        self.assertEqual(x.loc["near", "dual"], 8)
        self.assertFalse(t[t.entry == "Cefotetan"].used.any())
        self.assertTrue(t[t.used].key.is_unique)
        self.assertTrue(t.loc[t.used, "family"].ne("").all())

    def test_formula(self):
        m = Chem.MolFromSmiles("CCN.CCN.O=S(=O)(O)O")
        self.assertEqual(
            fragment(m), (Chem.MolToInchiKey(Chem.MolFromSmiles("CCN")), 2)
        )
        self.assertEqual(fragment(Chem.MolFromSmiles("CCN.CCCC")), ("", 0))
        x = read("multiple.csv").set_index("entry")
        self.assertEqual(x.at["Abacavir Sulfate", "copies"], 2)
        self.assertEqual(x.at["Abacavir Sulfate", "if_formula_unit_um"], 10)

    def test_uncertainty(self):
        a = table()
        z = fresh(a)
        self.assertTrue(z[z.picks == 5].fresh.eq(2).all())
        self.assertTrue(z[z.picks == 15].organoid_unknown.eq(9).all())
        self.assertTrue(z[z.picks == 15].organoid_growth.eq(3).all())
        self.assertEqual(a.loc[a.both, "increased_bronchosphere_area"].isna().sum(), 7)
        self.assertTrue(z.chance.between(0, 1).all())

    def test_costs(self):
        t = table()
        a = next_measurement(t)
        self.assertTrue(a.query("rule=='all positives'").second_saved.eq(1263).all())
        self.assertTrue(a.query("rule=='all positives'").two_missed.eq(0).all())
        b, missing = scenarios(t)
        for x in b.itertuples():
            self.assertEqual(x.total + x.saved, 2554)
            self.assertEqual(x.hidden_low + x.known_low, x.low_in_any)
            u = missing[missing["first"].eq(x.first) & missing.rule.eq(x.rule)]
            self.assertEqual(u.new_warning.sum(), x.hidden_low)
            self.assertEqual(x.retained_hits + x.missed_hits, 13)
        f = b.query("rule=='one SD'")
        self.assertEqual(list(f.known_low), [56, 55])
        self.assertTrue(f.chance_find_any_hidden.between(0, 1).all())

    def test_flags(self):
        u = pd.DataFrame(
            {
                "outcome": ["Active", "Inactive"],
                "phenotype": ["Inhibitor", "Inactive"],
                "potency_um": [10, np.nan],
            }
        )
        self.assertEqual(judge(u), "conflicting calls")
        self.assertEqual(judge(u.iloc[:1]), "potential interference")
        self.assertEqual(judge(u.iloc[:0]), "not covered")
        self.assertEqual(judge(u.iloc[1:]), "inactive")
        x = read("fresh_enzyme.csv")
        self.assertEqual((len(x), x.n.gt(0).sum(), x.at_ten.sum()), (15, 10, 0))

    def test_display(self):
        self.assertIn("Only six", display.svg())


if __name__ == "__main__":
    unittest.main()

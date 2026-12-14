"""Guard against adding unlike risks or quietly substituting a compound."""

import unittest

import pandas as pd

from case_panel import PROJECTS, differences, human


class Cases(unittest.TestCase):
    def arms(self, s):
        return pd.read_csv(human(s) / "measurements.csv", dtype=str)

    def test_splits(self):
        x = differences(self.arms("copd"))
        t = x[(x.study == "RESTORE") & x.unit.str.contains("events")]
        self.assertEqual(t.active_minus_control.astype(float).tolist(), [-22, -31, 9])

    def test_km_units(self):
        t = differences(self.arms("osteo")).iloc[0]
        self.assertEqual(
            (t.unit, t.active_minus_control), ("percentage points KM", "-13.6")
        )

    def test_oligomers(self):
        t = pd.read_csv(human("alz") / "coverage.csv", keep_default_na=False)
        r = t[t.name.eq("Sodium oligomannate")].iloc[0]
        self.assertFalse(r.single_structure)
        self.assertFalse(r.inchikey)

    def test_no_assay_substitution(self):
        t = pd.concat([pd.read_csv(human(s) / "coverage.csv") for s in PROJECTS])
        self.assertEqual(t.single_structure.sum(), 8)
        self.assertEqual(t.loc[t.at_10uM != "missing", "name"].tolist(), ["Cilostazol"])
        self.assertFalse(t.at_10uM.eq("held").any())

    def test_adjustment(self):
        t = differences(self.arms("alz"))
        gv = t[t.study == "GV-971 phase 3"]
        self.assertEqual(
            gv.active_minus_control.astype(float).tolist(), [-2.54, -2.15, 0.26, 1]
        )

    def test_fail_invalid_risk_or_duplicates(self):
        b = self.arms("osteo")
        with self.assertRaises(ValueError):
            differences(b.assign(active="104"))
        with self.assertRaises(ValueError):
            differences(pd.concat([b, b]))


if __name__ == "__main__":
    unittest.main()

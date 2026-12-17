"""The first-donor rule never reads a second score from the test family."""

import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

import outcomes as o
import rankings as m
from source import read


class TestDecision(unittest.TestCase):
    def test_first_measurement(self):
        z = read("compounds.csv")
        b = m.values(z)
        t = pd.DataFrame({"raw": np.arange(len(z))}, index=z.key)
        c = m.observed(t, z, "donor1")
        swapped = b.copy()
        swapped["donor2a"] = 1e5
        with patch.object(m, "values", return_value=swapped):
            pd.testing.assert_series_equal(c, m.observed(t, z, "donor1"))

    def test_consistency(self):
        z = read("compounds.csv")
        earlier = o.labels(True)
        link = o.labels()
        overlap = link.merge(earlier, on="key")
        self.assertEqual(len(overlap), 494)
        self.assertEqual(len(z), 913)
        for k in m.DONORS:
            np.testing.assert_allclose(
                overlap[k + "_x"], overlap[k + "_y"], rtol=0, atol=1e-12
            )
        self.assertEqual(link.both.sum(), 9)
        self.assertEqual(link[o.RETEST].isna().sum(), 903)
        self.assertEqual(link[o.LARGER].isna().sum(), 909)

    def test_rank_ties(self):
        t = pd.DataFrame({"raw": [1, 1, 2, 2]})
        first = pd.Series([2.0, 2.0, 1.0, 0.0])
        z = m.augment(t, first)
        self.assertEqual(z.loc[0, m.PLUS + "raw"], z.loc[1, m.PLUS + "raw"])
        self.assertAlmostEqual(z.loc[0, m.PLUS + "raw"], 0.625)
        with self.assertRaises(ValueError):
            m.augment(t, first.iloc[::-1])

    def test_other_family(self):
        a = read("compounds.csv").head(37).copy()
        k, g = m.chemistry(a)
        y = m.values(read("compounds.csv")).loc[a.key].to_numpy()
        idx = np.arange(len(a))
        for family in np.unique(g):
            held = idx[g == family]
            before = m.fit.ridge_blocks(k, idx, held, g, y)
            c = y.copy()
            c[held] = 1e6
            np.testing.assert_array_equal(
                before, m.fit.ridge_blocks(k, idx, held, g, c)
            )

    def test_agreement(self):
        t = m.original()
        self.assertEqual([a.key.nunique() for a in t], [588, 588, 691, 691])
        a = t[0].merge(o.labels(True), on="key")
        g = a[a.rule == m.BASE].sort_values("rank")
        row, short, z = o.grouped(g, m.DONORS[0])
        self.assertEqual(row["hits5"] + int((~z.both.head(5)).sum()), 5)
        self.assertEqual(
            row["fresh5"] + row["fresh_unknown5"] + row["fresh_missed5"], 5
        )
        self.assertEqual(short["n"], z[o.RETEST].notna().sum())

    def test_family_resampling(self):
        x = pd.DataFrame(
            {"key": list("abcde"), "family": list("aabcd"), "both": [1, 1, 0, 0, 0]}
        )
        r = {m.BASE: x, "same": x.copy(), "wrong": x.iloc[::-1]}
        q = pd.DataFrame(o.intervals(r, x, "both", 500)).set_index("rule")
        np.testing.assert_array_equal(q.loc["same", ["low", "high"]].to_numpy(), [0, 0])
        self.assertLess(q.at["wrong", "ap_gain"], 0)
        self.assertLessEqual(q.at["wrong", "high"], 0)

    def test_round(self):
        o.run(check=True)
        z = read("results.csv")
        main = z.query("pool=='near' and fraction==1")
        self.assertEqual(main.n.unique().tolist(), [817])
        self.assertTrue(main.loc[main.rule == m.BASE, "hits5"].eq(5).all())
        self.assertTrue(
            (main.fresh5 + main.fresh_unknown5 + main.fresh_missed5 == 5).all()
        )
        self.assertTrue((main.hits5 <= main.hits10).all())
        self.assertEqual(len(read("intervals.csv")), 4 * (main.rule.nunique() - 1))


if __name__ == "__main__":
    unittest.main()

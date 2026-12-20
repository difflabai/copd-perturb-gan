import unittest
from xml.etree import ElementTree as ET

import numpy as np

import area_chart as fig
import area_measure as a


class Study(unittest.TestCase):
    def test_readings(self):
        x = a.read("area.csv")
        self.assertEqual(len(x), 19)
        self.assertEqual(
            set(x.loc[x.bracket_0_at_p05, "entry"]), {a.LABELS[i] for i in [0, 6, 7]}
        )
        self.assertEqual((x.feed_uM != x.earlier_plot_uM).sum(), 2)
        self.assertEqual(x.fig2_center.notna().sum(), 9)
        self.assertLess((x.center - x.fig2_center).abs().max(), 0.021)
        self.assertTrue(x.center.between(x.lower, x.upper).all())
        self.assertTrue(x.center.between(x.center_lo, x.center_hi).all())
        self.assertTrue(((x.center_hi - x.center_lo) < 0.041).all())

    def test_boxes(self):
        x = np.full((812, 75, 3), 255)
        for y in (456, 553, 606):
            x[y - 1 : y + 2, 10:64] = 0
        x[551:556, 10:64] = 0
        np.testing.assert_array_equal(a.dark_lines(x, 37), [606, 553, 456])
        x[421:424] = 0
        with self.assertRaises(ValueError):
            a.dark_lines(x, 37)
        self.assertAlmostEqual(a.ordinate(571)[0], 1)
        self.assertAlmostEqual(a.ordinate(160)[0], 3)

    def test_height_check(self):
        x = a.read("light.csv")
        u = x.pivot(index=["entry", "amount_uM"], columns="panel", values="bar")
        d = (u["S2A"] - u["2A"]).dropna()
        self.assertEqual(len(d), 42)
        self.assertLess(d.abs().max(), 3.5)
        self.assertEqual(x.manual.sum(), 1)
        self.assertEqual(x[x.manual].entry.item(), a.LABELS[0])
        self.assertEqual(x[x.manual].y.item(), 340)
        self.assertLess(x.spread.max(), 3)
        self.assertGreater(
            u.loc[(a.LABELS[0], 5), "S2C"] - u.loc[(a.LABELS[0], 5), "S2A"], 80
        )

    def test_dilution(self):
        r = a.level(5, 0, False)
        self.assertAlmostEqual(r["d3"], 5 * 50 / 115)
        self.assertAlmostEqual(r["d10"], 5 * 100 / 165)
        self.assertAlmostEqual(r["d17"], 5 * 150 / 215)
        self.assertAlmostEqual(
            r["mean_3_to_21"], (7 * r["d3"] + 7 * r["d10"] + 4 * r["d17"]) / 18
        )
        self.assertLess(a.level(5, 30, False)["mean_3_to_21"], r["mean_3_to_21"])
        self.assertLess(a.level(5, 0, True)["mean_3_to_21"], r["mean_3_to_21"])
        with self.assertRaises(ValueError):
            a.level(-1, 0, False)
        self.assertAlmostEqual(a.REFERENCE[0], 0.876, places=3)

    def test_coverage(self):
        t = a.read("matches.csv")
        self.assertEqual(len(t), 15)
        self.assertEqual(t.pg_rank.notna().sum(), 9)
        self.assertEqual(t.used.sum(), 10)
        self.assertEqual((~t.earlier & t.used).sum(), 4)
        self.assertEqual(t.loc[t.pg_rank.le(3), "repurchase_increased_growth"].sum(), 1)
        self.assertEqual(t.loc[t.entry == a.LABELS[6], "pg_rank"].item(), 3)
        self.assertTrue(t.loc[t.entry == a.LABELS[7], "pg_rank"].isna().all())
        self.assertEqual(t.increased_colony_formation.notna().sum(), 3)
        self.assertEqual(t.center.notna().sum(), 6)
        self.assertEqual(t.increased_bronchosphere_area.sum(), 3)

    def test_preliminary_figure(self):
        t = a.read("feed.csv")
        v = t[t.label_source == "review figure"]
        self.assertEqual(set(v.entry), {a.LABELS[6]})
        x = t[t.entry == a.LABELS[6]].query(
            "feed_uM==5 and gel_uL==0 and previous=='retained'"
        )
        q = x.set_index("label_source")
        self.assertEqual(len(x), 2)
        self.assertAlmostEqual(
            q.at["published", "mean_3_to_21"] * 2,
            q.at["review figure", "mean_3_to_21"],
            places=6,
        )
        self.assertFalse(t.free_serum_average[t.entry != a.LABELS[0]].notna().any())

    def test_rank_conditions(self):
        for ties in [False, True]:
            self.assertEqual(a.rank_bound(4, ties)["min_positive"], 4)
            self.assertEqual(a.rank_bound(3, ties)["min_positive"], 4 if ties else 5)
            self.assertEqual(a.rank_bound(3, ties, 6)["min_positive"], 5)
            self.assertEqual(a.rank_bound(4, ties, 6)["min_positive"], 5)
        self.assertLess(a.rank_bound(3)["critical"], 1.5)
        self.assertGreater(a.rank_bound(3)["critical"], 1.4)

    def test_accessible(self):
        b = fig.render()
        r = ET.fromstring(b)
        self.assertEqual(r.get("role"), "img")
        self.assertIn("Unknown", b.decode())
        self.assertEqual(len(fig.records()), 6)
        self.assertEqual(fig.records()[0], ["Luteolin", "Yes", "Yes"])


if __name__ == "__main__":
    unittest.main()

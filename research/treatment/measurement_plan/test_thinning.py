"""Regression checks for amount-matched and intact-schedule controls."""

import unittest

import numpy as np
import pandas as pd

import thinning as th
import thinning_score as ts
from common import PINS, load


class TrainingOmissions(unittest.TestCase):
    def setUp(self):
        self.source = load(ts.bf.OUT / "copd" / "masks.csv")

    def test_amount(self):
        a, b = th.masks(self.source, th.AMOUNT, th.SEEDS[0])
        self.assertTrue(b.overlap.gt(0).all())
        keys = ["fold", "pert_dose"]
        pp = list(th.PARTS)
        pd.testing.assert_frame_equal(
            a.groupby(keys)[pp].sum(), self.source.groupby(keys)[pp].sum()
        )
        self.assertTrue(b.flags_changed.eq(b.overlap * 2).all())

    def test_intact(self):
        a, b = th.masks(self.source, th.TOGETHER, th.SEEDS[1])
        self.assertTrue(b.overlap.gt(0).all())

        def doses(t, label):
            return sorted(
                (fold, tuple(sorted(g.pert_dose)))
                for (fold, _), g in t[t[label]].groupby(["fold", "key"])
            )

        for k in th.PARTS:
            self.assertEqual(doses(a, k), doses(self.source, k))

    def test_singleton(self):
        mask = self.source.head(1).reset_index(drop=True)
        out, b = th.masks(mask, th.TOGETHER, th.SEEDS[2])
        self.assertTrue(mask.equals(out))
        self.assertTrue(b.overlap.eq(0).all())

    def test_invalid(self):
        t = self.source.copy()
        t.loc[0, "fold"] = 12
        for x in (t, pd.concat([self.source] * 2, ignore_index=True)):
            with self.assertRaises(ValueError):
                th.masks(x, th.TOGETHER, 123)
        with self.assertRaises(ValueError):
            th.masks(self.source, "invalid", 112)

    def test_forecast_coverage(self):
        for d in PINS:
            q = load(ts.bf.OUT / d / "excluded.csv.gz")
            for v in th.DRAWS:
                u = load(th.OUT / v / d / "forecast.csv.gz")
                self.assertTrue(
                    q[["position", "block"]].equals(u[["position", "block"]])
                )
                for m in ts.PG:
                    self.assertTrue(np.array_equal(u[m].notna(), u.supported))
        amounts = load(th.OUT / "results.csv")
        a = amounts[amounts.view.isin(th.DRAWS)]
        b = amounts[amounts.view.isin(ts.MEANS)]
        for row in b.itertuples():
            tag = row.view.split("-")[0]
            pick = a[
                a.disease.eq(row.disease)
                & a.weight.eq(row.weight)
                & a.method.eq(row.method)
                & a.view.str.startswith(tag)
            ]
            self.assertEqual(len(pick), 3)
            self.assertAlmostEqual(pick.accuracy.mean(), row.accuracy, places=12)

    def test_no_promotion(self):
        t = load(th.OUT / "decisions.csv")
        self.assertFalse(t.larger_than_random.any())
        self.assertTrue(t[t.disease.eq("copd")].randomized.all())
        self.assertFalse(t[t.disease.eq("alz")].complete.any())


if __name__ == "__main__":
    unittest.main()

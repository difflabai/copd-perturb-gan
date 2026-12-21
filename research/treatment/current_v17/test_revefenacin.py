"""Exercise arithmetic and verify each matched dose, including denominator discrepancies."""

import unittest
from fractions import Fraction
from itertools import product

import numpy as np
from scipy.stats import binom

import revefenacin as rv
from revefenacin import Arm, inputs


class TrialTests(unittest.TestCase):
    def test_invalid_counts(self):
        for args in [
            (0, 0, 0),
            (2, 3, 2),
            (-1, 5, 5),
            (4, 3, 3),
            (0.5, 2, 3),
            (True, 1, 1),
        ]:
            with self.assertRaises(ValueError):
                Arm(*args)
        with self.assertRaises(ValueError):
            Arm(1, 2, 6).assumed(-0.1)
        with self.assertRaises(ValueError):
            rv.summarize([])

    def test_independent_arms(self):
        a = Arm(5, 9, 10)
        b = Arm(1, 8, 8)
        low, high = a.exact(0.0125)
        self.assertAlmostEqual(binom.sf(4, 9, low), 0.0125)
        self.assertAlmostEqual(binom.cdf(5, 9, high), 0.0125)
        d = rv.newcombe(a, b)
        z = rv.newcombe(b, a)
        self.assertAlmostEqual(d["low"], -z["high"])
        self.assertAlmostEqual(d["difference"], 100 * (5 / 9 - 1 / 8))
        self.assertAlmostEqual(rv.newcombe(Arm(0, 3, 3), Arm(3, 3, 3))["low"], -100)

    def test_exact_bounds(self):
        a = Arm(1, 3, 6)
        b = Arm(2, 4, 5)
        c = Arm(0, 3, 4)
        d = Arm(4, 4, 6)
        r, w = rv.summarize([(a, b), (c, d)])
        shifts = [
            float(
                100
                * (
                    11 * (Fraction(1 + i, 6) - Fraction(2 + j, 5))
                    + 10 * (Fraction(k, 4) - Fraction(4 + l, 6))
                )
                / 21
            )
            for i, j, k, l in product(range(4), range(2), range(2), range(3))
        ]
        self.assertAlmostEqual(w[0], 11 / 21)
        self.assertAlmostEqual(min(shifts), r["worst"])
        self.assertAlmostEqual(max(shifts), r["best"])
        self.assertEqual(r["missing"], 7)
        self.assertLessEqual(r["worst"], r["same_low"])
        self.assertGreaterEqual(r["best"], r["same_high"])

    def test_tips(self):
        a = Arm(6, 10, 20)
        b = Arm(4, 10, 20)
        r, _ = rv.summarize([(a, b)])
        self.assertAlmostEqual(r["erases_at"], 20)
        self.assertAlmostEqual(r["oppose10"], 10)
        r, _w = rv.summarize([(a.documented(), b.documented())])
        self.assertTrue(np.isnan(r["erases_at"]))
        self.assertAlmostEqual(r["estimate"], 10)
        self.assertAlmostEqual(r["same_low"], r["worst"])

    def test_clip_changes_root(self):
        a = Arm(6, 10, 30)
        b = Arm(5, 10, 10)
        r, _ = rv.summarize([(a, b)])
        self.assertAlmostEqual(r["erases_at"], 15)
        a = Arm(9, 10, 13)
        b = Arm(6, 10, 14)
        r, _ = rv.summarize([(a, b)])
        q = r["erases_at"] / 100
        self.assertGreater(q, 0.4)
        self.assertAlmostEqual(a.assumed(0.9 - q), b.assumed(1.0))

    def test_ids_are_distinct(self):
        g = [
            {"title": "TD-4208-1", "description": "88 mcg", "id": "A"},
            {"title": "TD-4208-2", "description": "175 mcg", "id": "B"},
            {"title": "Placebo", "description": "Placebo", "id": "C"},
        ]
        self.assertEqual(inputs.group_map(g[::-1], False)["175"], "B")
        with self.assertRaises(ValueError):
            inputs.group_map(g + g[:1], False)
        g[0]["description"] = "175 mcg"
        with self.assertRaises(ValueError):
            inputs.group_map(g, False)


class DataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.arms = inputs.frozen()
        cls.a, cls.b, cls.c, cls.d = rv.summaries(cls.arms)

    def test_complete(self):
        self.assertEqual(len(self.arms), 8)
        self.assertEqual(len(self.a), 10)
        self.assertEqual(self.arms.started.sum(), 1487)
        self.assertEqual(self.arms[self.arms.dose != "88"].assessed.sum(), 786)
        self.assertEqual(self.arms[self.arms.dose != "88"].started.sum(), 1070)
        altered = self.arms.copy()
        altered.loc[1, "responders"] += 1
        with self.assertRaises(ValueError):
            inputs.validate(altered)

    def test_subject_weighting_independent_check(self):
        u = self.b[
            (self.b.subset == "all")
            & (self.b.against == "placebo")
            & (self.b.outcome == "assessed")
        ].set_index("weight")
        z = [
            Fraction(68, 139) - Fraction(46, 136),
            Fraction(67, 149) - Fraction(54, 140),
            Fraction(58, 110) - Fraction(45, 112),
        ]
        s = sum(w * diff for w, diff in zip([407, 406, 257], z, strict=True))
        self.assertAlmostEqual(u.loc["starters", "estimate"], float(100 * s / 1070))
        self.assertAlmostEqual(u.loc["equal", "estimate"], float(100 * sum(z) / 3))
        self.assertAlmostEqual(
            u.loc["starters", "estimate"] - u.loc["starters", "oppose10"],
            10
            * sum(
                w * (x + y)
                for w, x, y in [
                    (407, 59 / 198, 73 / 209),
                    (406, 48 / 197, 69 / 209),
                    (257, 19 / 129, 16 / 128),
                ]
            )
            / 1070,
        )
        self.assertTrue(
            np.allclose(self.c.groupby(["against", "studies"]).fraction.sum(), 1)
        )

    def test_no_cross_contamination(self):
        less = self.arms.copy()
        less.loc[less.trial.eq(inputs.THIRD), "responders"] = 0
        _, out, _, _ = rv.summaries(less)
        self.assertTrue(
            out[out.against.eq("88")].equals(self.b[self.b.against.eq("88")])
        )
        decisions = rv.assess(out)
        self.assertFalse(decisions["placebo"]["encouraging"])

    def test_safety_distinct(self):
        s = rv.safety(self.arms)
        r = s[
            s.study.eq("0127") & s.event.eq("serious") & s.against.eq("placebo")
        ].iloc[0]
        self.assertEqual([r.a, r.n, r.b, r.m], [5, 197, 7, 209])
        self.assertEqual(len(s), 10)
        q = rv.disposition(self.arms)
        self.assertEqual(q[q.scope.eq("all")].started.tolist(), [1069, 1094, 1093])


if __name__ == "__main__":
    unittest.main()

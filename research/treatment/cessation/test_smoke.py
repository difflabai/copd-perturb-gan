"""Check weights, group definitions, paired tests and controls without source RNA."""

import itertools
import unittest

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu

from cessation import (
    CONTROL,
    DISEASE,
    EXPOSURE,
    MAIN,
    adjusted,
    axes,
    counts,
    decision,
    ordering,
    paired,
    project,
    pvalue,
    unit,
)
from replication import external, rule
from smoke_inputs import AXES, POSITIVE, directions, mapped, training_smoke


class Direction(unittest.TestCase):
    def test_unchanged(self):
        full, land = directions()
        self.assertEqual(len(land), 899)
        self.assertEqual(len(full), 23623)
        self.assertGreater(full.direct.corr(full.separate), 0.8)

    def test_mapping(self):
        a = pd.DataFrame([[1, 2, 4, 91], [0, 1, -1, 89]], columns=list("abcd"))
        key = pd.Series(["B", "A", "A", None], index=a.columns)
        result = mapped(a, key)
        self.assertEqual(list(result.columns), ["A", "B"])
        np.testing.assert_allclose(result, [[3, 1], [0, 0]])
        with self.assertRaises(ValueError):
            mapped(a, pd.concat([key, key]))

    def test_training_excluded(self):
        a = pd.DataFrame([[1, 2], [3, 6], [9, 8], [4, 5]])
        m = pd.DataFrame({"copd": [0, 0, 1, 1], "current": [0, 1, 0, 1]})
        smoke = training_smoke(a, m)
        np.testing.assert_array_equal(smoke, [2, 4])
        a.loc[2:] = -1e9
        np.testing.assert_array_equal(smoke, training_smoke(a, m))
        with self.assertRaises(ValueError):
            training_smoke(a, m.iloc[::-1])

    def test_unit_and_dot(self):
        x = pd.DataFrame([range(5), range(4, -1, -1)], columns=POSITIVE)
        f = pd.DataFrame(dict.fromkeys(AXES, np.arange(5)), index=POSITIVE)
        smoke = pd.Series(np.arange(4), index=POSITIVE[:4])
        w = axes(x, smoke, f, f.index)
        self.assertEqual(len(w["landmarks_" + CONTROL]), 4)
        self.assertAlmostEqual(w[MAIN].sum(), 0)
        scores = project(x, w)
        np.testing.assert_allclose(scores[MAIN], [np.sqrt(10), -np.sqrt(10)])
        np.testing.assert_allclose(scores.CYP1B1, x.CYP1B1)
        with self.assertRaises(ValueError):
            unit(np.ones(5))


class Sampling(unittest.TestCase):
    def test_pairs(self):
        m = pd.DataFrame({"id": ["a", "b", "a", "b", "b"], "week": [4, 16, 0, 0, 4]})
        x = pd.DataFrame({"score": [4, 10, 2, 4, 6]})
        np.testing.assert_allclose(paired(m, x, "average").score, [2, 4])
        np.testing.assert_allclose(paired(m, x, "first").score, [2, 2])
        np.testing.assert_allclose(paired(m, x, "last").score, [2, 6])
        self.assertEqual(list(paired(m, x, 16).index), ["b"])
        with self.assertRaises(ValueError):
            paired(m, x.iloc[::-1], "average")
        m.loc[4, "week"] = 16
        with self.assertRaises(ValueError):
            paired(m, x, "average")

    def test_null(self):
        self.assertEqual(pvalue([0, 0, 0]), 1)
        self.assertEqual(pvalue([1, 2, 3, 5]), 0.125)
        self.assertEqual(pvalue([1, -1]), 1)
        with self.assertRaises(ValueError):
            pvalue([np.nan, 1])

    def test_sampling(self):
        a = np.array([1, 1, 2, 6])
        b = np.array([1, 2, 0])
        rng = np.random.default_rng(22)
        ra = counts(len(a), 20, rng)
        rb = counts(len(b), 20, rng)
        obs, x = ordering(a, b, ra, rb)
        self.assertAlmostEqual(obs, mannwhitneyu(a, b).statistic / 12)
        for i in range(20):
            u = np.repeat(a, np.rint(ra[i] * len(a)).astype(int))
            v = np.repeat(b, np.rint(rb[i] * len(b)).astype(int))
            self.assertAlmostEqual(x[i], mannwhitneyu(u, v).statistic / 12)

    def test_nuisance(self):
        a = np.array([0, 1, 0, 1, 0, 1])
        z = np.arange(len(a))
        self.assertAlmostEqual(adjusted(10 * a + 3 * z, a, z[:, None]), 10)
        self.assertTrue(np.isnan(adjusted(a, a, a[:, None])))
        m = pd.DataFrame(
            {
                "age": z,
                "male": a,
                "pack_years": z + 1,
                "copd": [0, 0, 1, 0, 1, 0],
                "current": [1, 0, 1, 0, 1, 1],
            }
        )
        case, ref = list(external(m, "small_current"))
        self.assertEqual((case[1].sum(), case[2].sum()), (2, 2))
        self.assertEqual((ref[1].sum(), ref[2].sum()), (2, 2))
        self.assertFalse((case[1] & ref[1]).any())

    def test_choice(self):
        p = pd.DataFrame(
            [
                {
                    "method": MAIN,
                    "visit": "average",
                    "decrease": 7,
                    "mean_high": -1,
                    "p": 0.05,
                }
            ]
        )
        c = pd.DataFrame(
            [
                {
                    "comparison": x,
                    "method": MAIN,
                    "auc": 0.7,
                    "low": 0.54,
                    "adjust_all": 0.1,
                }
                for x in [*DISEASE, EXPOSURE]
            ]
        )
        g = pd.DataFrame(
            [
                {"comparison": k, "baseline": "landmarks_" + b, "clear": True}
                for k, b in itertools.product(
                    [*DISEASE, EXPOSURE], ["empirical", "direct"]
                )
            ]
        )
        self.assertTrue(decision(p, c, g).prefer_separate.iloc[0])
        g.loc[0, "clear"] = False
        self.assertFalse(decision(p, c, g).prefer_separate.iloc[0])
        with self.assertRaises(KeyError):
            decision(p, c, g.iloc[1:])

    def test_confirm(self):
        c = pd.DataFrame(
            [
                {
                    "comparison": x,
                    "method": MAIN,
                    "analysis": "primary",
                    "study": s,
                    "auc": 0.25,
                    "low": 0.1,
                    "high": 0.45,
                    "adjust_all": -1,
                }
                for x, s in itertools.product(DISEASE, ["one", "two"])
            ]
        )
        g = pd.DataFrame(
            [
                {
                    "comparison": k,
                    "analysis": "primary",
                    "study": s,
                    "baseline": "landmarks_" + b,
                    "clear": False,
                }
                for k, s, b in itertools.product(
                    DISEASE, ["one", "two"], ["empirical", "direct"]
                )
            ]
        )
        self.assertTrue(rule(c, g).negative_repeated.iloc[0])
        c.loc[c.comparison.eq(DISEASE[1]), "high"] = 0.51
        self.assertFalse(rule(c, g).negative_repeated.iloc[0])
        with self.assertRaises(ValueError):
            rule(c.iloc[:-1], g)


if __name__ == "__main__":
    unittest.main()

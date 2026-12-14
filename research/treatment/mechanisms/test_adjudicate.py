"""Artificial examples only. No held molecular outcomes are accessed."""

import unittest

import numpy as np
import pandas as pd

from forecast import FP, FULL, MAIN, OBS
from growth import A549, summarize
from responses import standard
from score_held import (
    agreement,
    binary,
    decision,
    draws,
    intersections,
    judged,
    performance,
    pick,
    readable,
    report,
    residual,
)


class CheckGrowth(unittest.TestCase):
    def test_median(self):
        # Taking medians in the other order would produce zero, not −1.
        x = pd.DataFrame(
            {"a": [-3, 0, 0], "b": [0, -3, 0], "c": [-1, -1, 0], "d": [-1, 0, 0]},
            index=[A549, "b", "c"],
        )
        link = pd.DataFrame(
            {"column_name": list("abcd"), "dose": 2.5, "key": ["A", "A", "A", "B"]}
        )
        t = summarize(x, link, ["A", "B", "C"], True)
        self.assertEqual(t.loc["A", "median_log2"], -1)
        self.assertEqual(t.loc["A", "cross_line"], "unknown")
        self.assertEqual(t.loc["B", "growth"], "warning")
        self.assertEqual(t.loc["C", "growth"], "unknown")
        self.assertEqual(t.loc["C", "lines"], 0)
        self.assertEqual(
            summarize(x, link, ["A", "B", "C"], False).loc["B", "growth"], "unknown"
        )

    def test_missing(self):
        x = pd.DataFrame(
            {"marker": [-1.0] * 101, "other": [0.0] * 101}, index=[A549, *range(100)]
        )
        x.iloc[0] = np.nan
        link = pd.DataFrame(
            {"column_name": ["marker", "other"], "dose": 2.5, "key": ["A", "B"]}
        )
        t = summarize(x, link, ["A", "B"], True)
        self.assertEqual(t.loc["A", "growth"], "warning")
        self.assertEqual(t.loc["B", "growth"], "unknown")
        t = summarize(x, link, ["A", "B"], False)
        self.assertEqual(t.loc["B", "growth"], "clear")
        x.iloc[1] = np.nan
        self.assertEqual(
            summarize(x, link, ["A", "B"], True).loc["A", "growth"], "unknown"
        )
        with self.assertRaises(ValueError):
            summarize(x, pd.concat([link, link]), ["A", "B"], False)
        with self.assertRaises(ValueError):
            summarize(x, link.assign(dose=10), ["A", "B"], False)

    def test_missing_keys(self):
        x = pd.DataFrame({"a": [0]}, index=[A549])
        link = pd.DataFrame({"column_name": ["a"], "dose": 2.5, "key": ["A"]})
        with self.assertRaises(ValueError):
            summarize(x, link, ["other"], False)


class CheckOutcome(unittest.TestCase):
    def test_consistency(self):
        x = np.array([[3, 2, 1, 0], [2, 2, 2, 0], [3, 2, np.nan, 0], [2, 1, 2, 1]])
        z = np.array([[3, 2, 1, 0]] * 4)
        axis = np.array([1, 2, 3, np.nan])
        np.testing.assert_array_equal(readable(x, axis), [True, False, False, True])
        np.testing.assert_array_equal(
            binary(np.array([np.nan, 0.3, 0.5, 0.6]), 0.5),
            ["unknown", "fail", "fail", "pass"],
        )
        np.testing.assert_allclose(agreement(x, z)[0], 1)
        v = residual(x, z, axis)
        self.assertTrue(np.isnan(v[:3]).all())
        self.assertAlmostEqual(v[3], 0)

    def test_baseline(self):
        keys = [f"z{a:02d}" for a in reversed(range(12))]
        np.testing.assert_array_equal(pick(np.ones(12), keys), np.arange(11, 1, -1))
        with self.assertRaises(ValueError):
            pick(np.zeros(3), ["A", "B", "A"])

    def test_family_resampling(self):
        a = draws(["F", "A", "F"], reps=200)
        np.testing.assert_allclose(a.sum(axis=1), 1)
        np.testing.assert_array_equal(a[:, 0], a[:, 2])
        self.assertEqual(set(a[:, 1]), {0, 1 / 3, 1})
        np.testing.assert_array_equal(draws(["F", "F"], reps=6), np.full((6, 2), 0.5))

    def test_complete(self):
        n = 25
        keys = np.array([f"m{i:02d}" for i in range(n)])
        t = pd.DataFrame({"key": keys, "family": keys, "name": keys})
        axis = np.arange(12, dtype=float)
        x = standard(np.stack([axis] * 15 + [-axis] * 10))
        x[0] = np.nan
        lo = x.copy()
        lo[17:] = np.nan
        data = {"target": x, "lower": lo, "other": x}
        growth = pd.DataFrame(
            {"cross_line": "unknown", "A549": "clear", "growth": "clear"}, index=keys
        )
        measured = judged(t, axis, data, 0.05, keys, growth)
        methods = {k: np.zeros_like(x) for k in FULL}
        methods[MAIN] = np.nan_to_num(x) * 0.95
        result, groups = performance("all", 1, measured, x, methods, axis, 0.05, True)
        self.assertEqual(result.hits.sum(), 10)
        self.assertEqual(result.checks_clear.sum(), 2)
        self.assertEqual(result.unresolved.sum(), len(FULL) - 1)
        self.assertEqual(result.expected_hits.iloc[0], 4)
        self.assertTrue(result.loc[result.method.eq(FP), "spearman"].isna().all())
        self.assertTrue(decision(result)["passes"])
        self.assertEqual(report(measured).loc[1, "lower_hits"], 2)
        self.assertEqual(len(intersections(groups, measured)), 66)
        result.loc[result.method == OBS, "low"] = -1
        self.assertFalse(decision(result)["passes"])
        result.loc[result.method == OBS, "low"] = 1
        result.loc[result.method == FP, "hits"] = 9
        self.assertFalse(decision(result)["passes"])


if __name__ == "__main__":
    unittest.main()

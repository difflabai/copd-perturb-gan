import unittest

import numpy as np
import pandas as pd

from specificity import LABA, disjoint, residuals, simultaneous


class Checks(unittest.TestCase):
    def test_identical(self):
        z = pd.DataFrame({"a": [1.0] * 4, "b": [-1.0] * 4, "c": [0.0] * 4})
        r = simultaneous(z)
        np.testing.assert_array_equal(r.max_sign_p, [0.125, 0.125, 1])
        self.assertEqual(r.assignments.iloc[0], 16)

    def test_different(self):
        a = pd.DataFrame({"a": [1.0] * 5, "b": [-1, 1, 1, 1, 1]})
        r = simultaneous(a)
        self.assertAlmostEqual(r.max_sign_p.iloc[0], 4 / 32)
        self.assertAlmostEqual(r.both_doses_bound.iloc[0], 8 / 32)

    def test_span(self):
        a = np.eye(30, 3) * 2**-0.5
        a[8:11] = -a[:3]
        w = pd.DataFrame(a, columns=[*LABA, "different"])
        x = pd.DataFrame(np.stack([a[:, 2], -a[:, 2], a[:, 2]]))
        r, _ = residuals(x, w)
        one = r[(r.rule == "different") & (r.remove == 0)].iloc[0]
        self.assertAlmostEqual(one.weight_in_span, 0)
        self.assertEqual(one.after_span_positive, 2)
        self.assertTrue(r[r.rule.isin(LABA)].after_span_positive.isna().all())

    def test_exclude_both(self):
        s = pd.DataFrame(
            {"a": [0, 1, 2], "b": [3, 4, 5], "strict": [True, False, False]},
            index=["A", "B", "C"],
        )
        table = disjoint(s, {"A", "C"}, pd.DataFrame({"q": [0, 0, 1, 1, 0, 0]}))
        self.assertEqual(table.n.to_list(), [1, 2, 1])
        self.assertEqual(table.positive.to_list(), [0, 1, 0])
        self.assertEqual(table.ties.to_list(), [0, 1, 1])

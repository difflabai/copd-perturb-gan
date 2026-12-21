import unittest

import numpy as np
import pandas as pd
from conditional_limit import TARGET, P, a, c, groups, inputs, optimum, solve


class BestPossible(unittest.TestCase):
    def test_bound(self):
        v = np.array([1, 0, 0, 1, 0, 1])
        w = np.array([1.0, 2.0, 3.0, 0.0, 1.0, 2.0])
        m, loss = optimum(v, w)
        self.assertAlmostEqual(m, 1 / 3)
        self.assertAlmostEqual(loss, 2)
        for p in np.linspace(0, 1, 101):
            self.assertAlmostEqual(
                np.sum(w * (v - p) ** 2), loss + w.sum() * (p - m) ** 2
            )
        for e in [np.zeros(6), np.ones(6)]:
            self.assertEqual(optimum(e, w), (e[0], 0.0))

    def test_invalid(self):
        for e, w in [
            ([0.2, 0], [1, 1]),
            ([0], [0]),
            ([1, 0], [-1, 3]),
            ([1, 1], [float("nan"), 1]),
            ([1, 0], [1]),
        ]:
            with self.assertRaises(ValueError):
                optimum(e, w)

    def test_weighted_identity_for_fold_split(self):
        d = pd.DataFrame(
            {
                "row": np.arange(210),
                "arm": np.tile([0, 1], 105),
                "event": np.tile([1, 0, 0, 1, 0, 1], 35),
                "day": np.tile([2, 3, 720, 732, 704, 375, 520], 30),
            }
        )
        f = inputs(c.frozen())
        scores = a.losses(d, f)[0]
        z = []
        for (size, model), v in scores.items():
            z.append(
                {
                    "size": size,
                    "model": model,
                    "average": v.mean(),
                    "brier365": v[:, 0].mean(),
                    "brier700": v[:, 1].mean(),
                }
            )
        q, r, m = solve(d, f, pd.DataFrame(z))
        self.assertTrue((m.minimum <= m.combined_minimum + 1e-13).all())
        self.assertEqual(len(groups(d)), 18)
        self.assertEqual(len(q), 18)
        self.assertEqual(len(r), 124)
        self.assertTrue((r.excess >= 0).all())
        with self.assertRaises(AssertionError):
            solve(d, f, pd.DataFrame(z).assign(brier700=0))

    def test_real_aggregate(self):
        q = pd.read_csv(P / "limits.csv")
        self.assertEqual(len(q), 62)
        self.assertTrue((q.excess >= 0).all())
        self.assertEqual(int(q.required.sum()), 10)
        self.assertFalse(q.loc[q.required, "possible"].any())
        self.assertAlmostEqual(q.minimum.iloc[0], 0.20631296122, places=10)
        self.assertTrue(q.loc[q.model.eq(a.FINAL), "possible"].all())
        self.assertEqual(len(q.loc[q.model.eq(TARGET)]), 2)

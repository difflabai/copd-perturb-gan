"""Check whole-library generalization on labels invented for tests."""

import unittest

import numpy as np
import pandas as pd

import library_base as base
import library_eval as score
import library_fit as fit
from three_search import PG


class Transfer(unittest.TestCase):
    def test_registry(self):
        t = base.frozen()
        for k, size in [("all", 913), ("strict", 699)]:
            tr, te, g = base.split(t, k, 1.0)
            self.assertEqual(len(te), 113)
            self.assertEqual(len(tr), size)
            self.assertTrue(set(t.key.str[:14][tr]).isdisjoint(t.key.str[:14][te]))
            self.assertEqual(t.family[te].nunique(), 72)
            self.assertEqual(t.family[tr].isin(t.family[te]).sum(), size - 699)
            self.assertEqual(len(set(g)), 4)
            low, m, _ = base.split(t, k, 0.25)
            self.assertTrue(set(low) < set(tr))
            self.assertTrue(
                set(t.family[low]).isdisjoint(t.family[list(set(tr) - set(low))])
            )
            np.testing.assert_array_equal(m, te)
        self.assertTrue(np.isnan(fit.outcomes(t)[te]).all())
        self.assertTrue(np.isfinite(fit.outcomes(t)[~t.test]).all())

    def test_no_activity_is_not_a_neighbor(self):
        kernels = [np.eye(12) for _ in range(6)]
        tr, te = np.arange(8), np.arange(8, 12)
        o = fit.estimate(kernels, tr, te, np.zeros(8))
        np.testing.assert_array_equal(o, 0.0)
        with self.assertRaises(ValueError):
            fit.estimate(kernels, tr, te, np.full(8, np.nan))
        with self.assertRaises(ValueError):
            fit.estimate(kernels, tr, tr[:2], np.ones(8))

    def test_reserved_does_not_affect_training(self):
        a = np.arange(20)
        g = a[:16] // 4
        y = a[:16] / 4
        rng = np.random.default_rng(5)
        u = rng.random((20, 21))
        v = u @ u.T
        x, _, _ = fit.design([v] * 6, a[:16], a[16:], g, y)
        v[16:, :] = 0.0
        v[:, 16:] = 0.0
        v[16:, 16:] = np.eye(4)
        b, z, _ = fit.design([v] * 6, a[:16], a[16:], g, y)
        np.testing.assert_array_equal(x, b)
        self.assertEqual(z.shape, (4, 16))
        self.assertTrue(np.isfinite(z).all())

    def test_five_per_library(self):
        n = 32
        ix = np.arange(n)
        keys = [f"k{i:02d}" for i in ix]
        x = pd.DataFrame(
            {
                "key": keys,
                "fold": 0,
                "family": keys,
                "z": -ix,
                "hit": ix < 5,
                "prior": False,
                "both": ix < 1,
                "hit_low": ix < 2,
                "suppressed": ix > 29,
                "suppressed_low": ix > 27,
                "relative": False,
                "barrier": np.nan,
                "colony": np.nan,
                "area": np.nan,
                "fresh": np.nan,
                "atp": np.nan,
            }
        )
        z = x[["key"]].copy()
        z[PG] = -ix
        z["opposite"] = ix
        z["same"] = -ix
        c = pd.concat(
            [
                z.sort_values(k, ascending=False)
                .head(5)[["key"]]
                .assign(rule=k, position=np.arange(1, 6))
                for k in [PG, "same", "opposite"]
            ]
        )
        t, a = score.grade(x, z, c, "All", ("strict", "Donor 1", 1.0), 200)
        self.assertEqual(len(a), 15)
        w = t.set_index("rule")
        self.assertEqual(w.at[PG, "hits"], 5)
        self.assertEqual(w.at[PG, "both"], 1)
        self.assertEqual(w.at[PG, "area_unknown"], 5)
        self.assertEqual(w.at["opposite", "hits"], 0)
        self.assertEqual(w.at["opposite", "suppressed"], 2)
        self.assertEqual(w.at["same", "hits_gain_low"], 0)


if __name__ == "__main__":
    unittest.main()

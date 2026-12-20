"""Check order, retained features and denominators of the enlarged growth test."""

import unittest

import numpy as np
import pandas as pd

import three_growth_chart as chart
import three_growth_eval as e
import three_growth_fit as g
from three_base import table


class OrderChecks(unittest.TestCase):
    def test_lexical_ties(self):
        v = pd.DataFrame(
            {
                "key": list("abcdefghijkl"),
                "fold": [0, 1] * 6,
                g.PG: [0.1] * 10 + [0.2, 0.1],
                g.RAW: [5, 6, 7, 5, 4, 3, 2, 4, 7, 1, 0, 1],
            }
        )
        v[g.NEW] = v[g.PG]
        z = e.ordinal(v[g.NEW], v[g.RAW])
        self.assertEqual(z[3], z[0])
        self.assertEqual(z[2], z[8])
        self.assertTrue(z[10] > z[1] > z[3] > z[6])
        self.assertEqual(
            g.order(v, g.NEW).key.tolist(),
            v.key.to_numpy()[np.argsort(-z, kind="stable")].tolist(),
        )
        self.assertEqual(g.order(v, g.PG).key.iloc[1], "a")
        self.assertEqual(g.order(v, g.NEW).key.iloc[1], "c")
        self.assertTrue(g.order(v, g.PG, True).fractional.max() == 1)
        with self.assertRaises(ValueError):
            e.ordinal([1, np.nan], [3, 4])

    def test_shift_without_new_evidence(self):
        v = pd.DataFrame(
            {"fold": [0, 0, 1, 1], g.PG: [0.1, 0.1, 0.5, 0.9], g.RAW: [2, 3, 1, 4]}
        )
        a = e.reversals(v, "toy")
        self.assertEqual(a.new_ties.sum(), 1)
        self.assertEqual(a.reversed.sum(), 2)
        self.assertEqual(a[a.groups == "same"].reversed.item(), 0)

    def test_first_hides_query_outcome(self):
        vals = np.arange(30, dtype=float) / 6 - 2
        x = vals.copy()
        x[:5] = [1.96, 1.961, -1.96, -1.961, 9.0]
        a, b, c = g.rank_inputs(x)
        np.testing.assert_array_equal(b[:5, 1], [0, 1, 0, 0, 1])
        np.testing.assert_array_equal(c[:5, 0], [*a[:4], 6.0])
        self.assertRaises(ValueError, e.ordinal, a, np.full(30, np.inf))


class SavedChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t, cls.data, cls.z, cls.top = g.frozen()
        cls.x = e.verify(cls.t, cls.data)
        cls.v = cls.z[cls.z.fraction.eq(1)].reset_index(drop=True)
        cls.q = cls.top[cls.top.fraction.eq(1)].copy().reset_index(drop=True)

    def test_summary(self):
        a, _, p = e.compare(self.x, self.v, self.q, 1, 80)
        self.assertEqual(a.unknown.sum(), 0)
        self.assertEqual(a.budget.unique().tolist(), [20])
        self.assertTrue(p.groupby("rule").key.nunique().eq(20).all())
        self.assertEqual(
            a.set_index("rule")
            .loc[[g.RAW, g.PG, g.NEW, "Without first / ParticleGAN"], "hits"]
            .tolist(),
            [10, 10, 10, 1],
        )
        self.assertEqual(a.loc[a.rule == g.NEW, "folds_still_tied"].item(), 0)

    def test_top_order(self):
        for rule in [g.PG, g.RAW, g.NEW, "Without first / ParticleGAN"]:
            v = self.q[self.q.rule == rule]
            for k in range(4):
                rows = self.v[self.v.fold == k]
                cols = [rule, g.RAW] if rule == g.NEW else [rule]
                by_key = sorted(
                    rows.index,
                    key=lambda j: (*[-rows.at[j, c] for c in cols], rows.at[j, "key"]),
                )
                self.assertEqual(
                    v[v.fold == k].key.tolist(), rows.loc[by_key[:5], "key"].tolist()
                )
        q = self.q.copy()
        q.iloc[[0, 1]] = q.iloc[[1, 0]].assign(position=[1, 2]).values
        with self.assertRaises(ValueError):
            e.compare(self.x, self.v, q, 1, 10)

    def test_later(self):
        a, b = e.followup(self.v, self.x)
        self.assertTrue(a.total.eq(15).all() and a.eligible.eq(10).all())
        self.assertTrue(b.loc[~b.eligible, "group_rank"].isna().all())
        self.assertTrue(b.groupby(["rule", "percentile"]).chosen.sum().eq(3).all())
        self.assertTrue(b.loc[b.chosen, e.LATER[0]].notna().all())
        self.assertTrue(
            b.loc[
                b.entry.eq("Luteolin") & b.rule.eq("Without first / ParticleGAN"),
                "among_fresh",
            ]
            .eq(1)
            .all()
        )
        self.assertTrue(b.loc[b.entry.eq("Abacavir Sulfate"), "overall"].isna().all())

    def test_input_selection(self):
        w = table(g.OUT / "weights.csv")
        for arm, drop in g.ARMS.items():
            d = w.loc[w.rule.eq(g.method(arm))]
            self.assertTrue(len(d) >= 4)
            self.assertTrue(d[drop].eq(0).all().all())
            np.testing.assert_allclose(d[g.FEATURES].sum(1), 1)
        start = w[w.rule.eq(e.BASE) & w.fraction.eq(1)]
        self.assertTrue(start[g.RAW].eq(1).all())
        h = table(g.OUT / "training.csv")
        self.assertEqual(len(h[h.method.eq(g.PG) & h.completed]), 64)
        self.assertTrue(
            h[h.run.eq("3-100-Without-first") & h.method.eq(g.PG)]
            .accepted.eq(False)
            .all()
        )
        j = self.v["Without first / ParticleGAN"]
        self.assertTrue(
            j[self.v.fold == 3].equals(
                self.v.loc[self.v.fold == 3, "Without first / Starting winner"]
            )
        )

    def test_cross_check_and_chart(self):
        a = self.data.copy()
        a.loc[0, "donor1"] += 0.01
        with self.assertRaises(AssertionError):
            e.verify(self.t, a)
        self.assertEqual(chart.chart(), chart.DEST.read_text())


if __name__ == "__main__":
    unittest.main()

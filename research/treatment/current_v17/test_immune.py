"""Check public data summaries, paired exclusions and matched score changes."""

import unittest
from xml.etree import ElementTree

import numpy as np
import pandas as pd

import immune_chart as chart
import immune_fit as fit
import immune_trial as t
from immune_predict import MAP, PG, RAW, ROOT


def pair():
    rng = np.random.default_rng(213)
    x = rng.normal(size=(6, 302))
    z = x + rng.normal(size=x.shape) + np.linspace(-1, 1, x.shape[1])
    return fit.Matched(
        "other-mac", np.arange(302).astype(str), np.arange(1, 7), np.full(6, 24), x, z
    )


class MatchedSources(unittest.TestCase):
    def test_independent_donors(self):
        p = pair()
        a = fit.mf.build(p, 5)
        p.active[4] += np.arange(302) * 500
        p.control[4] += np.arange(302)[::-1]
        b = fit.mf.build(p, 5)
        self.assertEqual(a.space.signature(), b.space.signature())
        for k in ["direct", "projected", "loading"]:
            np.testing.assert_array_equal(getattr(a, k), getattr(b, k))
        self.assertFalse(np.array_equal(a.space.coord, b.space.coord))

    def test_unique_donor_pairs(self):
        p = pair()
        p.donor[1] = 1
        with self.assertRaises(ValueError):
            fit.mf.build(p, 1)
        p = pair()
        p.time[2] = 6
        with self.assertRaises(ValueError):
            p.validate()

    def test_treatment_matches(self):
        t.pred.lock()
        x = pd.read_csv(ROOT / "held.csv")
        s = pd.read_csv(ROOT / "summary.csv")
        for row in s.itertuples():
            u = x[(x.group == row.group) & (x.drug == row.drug) & (x.rule == row.rule)]
            self.assertEqual(u.held.nunique(), 6)
            if row.rule == "zero":
                self.assertTrue(np.isnan(row.identified))
                continue
            self.assertEqual(row.identified, (u.margin > 0).sum())
            self.assertEqual(row.positive, (u.cosine > 0).sum())
            self.assertAlmostEqual(row.mse, u.mse.mean())

    def test_paired_contrasts(self):
        table = pd.read_csv(ROOT / "trial.csv")
        a = table[
            (table.panel == "intersection")
            & (table.group == "other")
            & (table.tissue == "Sputum")
            & (table.subset == "everyone")
        ]
        m = a.pivot(index="rule", columns="test", values="score")
        np.testing.assert_allclose(
            m["match"] - m.steroid, m["vs steroid"], atol=1.0e-14
        )
        for ctrl in (RAW, MAP):
            for name, k in [("match", "match"), ("separation", "vs steroid")]:
                self.assertAlmostEqual(
                    m.loc[PG, name + " gain over " + ctrl],
                    m.loc[PG, k] - m.loc[ctrl, k],
                )
        old = pd.read_csv(ROOT / "changes.csv")
        q = old[
            (old.panel == "intersection")
            & (old.tissue == "Sputum")
            & (old.subset == "everyone")
        ].set_index("rule")
        np.testing.assert_allclose(
            m["match"] - m["vs airway"], q.loc[m.index, "matched"], atol=1.0e-14
        )

    def test_no_fill(self):
        a = pd.read_csv(ROOT / "availability.csv")
        self.assertEqual(set(a.gene), set(t.panel()))
        self.assertEqual(a.available.sum(), 16615)
        self.assertEqual(a.identical_probes.sum(), 16608)
        self.assertFalse((a.identical_probes & ~a.available).any())
        b = pd.read_csv(ROOT / "trial.csv")
        self.assertEqual(b.features.unique().size, 4)
        self.assertEqual(set(b.features), {16615, 16608, 20532, 47195})
        self.assertEqual(t.judge(b)["original"], "unavailable")

    def test_donor_steroid_coupled(self):
        q = pd.read_csv(ROOT / "donor.csv")
        self.assertTrue(
            q.groupby(["rule", "group", "lab"]).omit.nunique().isin([4, 6]).all()
        )
        x = q[q.lab == "airway"]
        for _, p in x.groupby(["rule", "group"]):
            self.assertAlmostEqual(p.vs_steroid.max() - p.vs_steroid.min(), 0.0)
            self.assertAlmostEqual(p.match.max() - p.match.min(), 0.0)

    def test_diagram(self):
        self.assertEqual(chart.CHART.read_text(), chart.render())
        ElementTree.fromstring(chart.render())


if __name__ == "__main__":
    unittest.main()

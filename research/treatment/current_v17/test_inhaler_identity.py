"""Keep subgroup contrasts distinct from a molecular match in the airway trials."""

import unittest

import numpy as np

from iteration_scope import local_imports, require_local

with local_imports():
    import inhaler_groups as g
    import inhaler_identity as m
    from inhaler_identity import BD, FF, FP, read
require_local(g, m)


class TestAirways(unittest.TestCase):
    def test_sources(self):
        g.run(None, True)
        m.run(None, None, True)
        self.assertEqual(len(read(g.P / "other_inhaler.csv")), 5)
        self.assertEqual(len(read(m.P / "similarity.csv")), 2 * 4 * 68 * 3)

    def test_interactions(self):
        t = read(g.P / "effects.csv")
        got = g.contrasts(t)
        group = got[(got.endpoint == "moderate or severe") & (got.correlation == 0)]
        self.assertEqual(len(group), 3)
        np.testing.assert_allclose(
            group.estimate, [0.48 / 1.03, 0.49 / 0.94, 0.56 / 0.88]
        )
        self.assertTrue((got[got.endpoint == "moderate or severe"].upper < 1).all())
        self.assertEqual(group.low.tolist(), ["<100", "<100", "<90"])
        self.assertEqual(set(t[t.endpoint == "severe"].study), {"ETHOS"})
        self.assertTrue(got[got.endpoint == "SGRQ"].estimate.lt(0).all())
        with self.assertRaises(ValueError):
            g.contrasts(t.iloc[1:])

    def test_infections(self):
        z = read(g.P / "pneumonia.csv")
        self.assertEqual(z.groupby("mcg").events.sum().to_dict(), {160: 75, 320: 90})
        self.assertEqual(z.groupby("mcg").n.sum().to_dict(), {160: 2124, 320: 2144})
        for _, t in z.groupby("mcg"):
            self.assertEqual(t.control_events.sum(), 48)
            self.assertEqual(t.control_n.sum(), 2124)
        self.assertEqual(z[z.mcg == 320].n.tolist(), [382, 1452, 310])
        with self.assertRaises(ValueError):
            g.recover([], [])

    def test_paired_airways(self):
        v = read(m.P / "match.csv")
        z = m.joint(v)
        a = z[
            (z.form == "main")
            & (z.nm == 1000)
            & (z.label == "named")
            & (z.panel == "all")
            & (z.strings == 1)
        ]
        self.assertEqual(
            set(a[a.both_correct].tissue), {"reference", "generated", "projected"}
        )
        self.assertEqual(a[a.passed].tissue.tolist(), ["reference"])
        self.assertFalse(a[a.tissue == "generated"].both_positive.item())
        with self.assertRaises(ValueError):
            m.joint(v.iloc[1:])
        chosen = v.query(
            "tissue=='generated' and panel=='all' and label=='named' and form=='main' and nm==1000 and strings==1"
        ).set_index("study")
        self.assertEqual(chosen.at["DISARM", "choice"], BD)
        self.assertEqual(chosen.at["fluticasone_6mo", "choice"], FP)
        self.assertEqual(chosen.at["DISARM", "removed"], "VIM")
        self.assertEqual(chosen.at["fluticasone_6mo", "removed"], "ZBTB16")
        self.assertEqual(chosen.at["DISARM", "people"], 36)
        self.assertEqual(chosen.at["fluticasone_6mo", "people"], 53)
        self.assertEqual(chosen.at["Healthy", "people"], 11)
        self.assertTrue(chosen.draws.eq(5000).all())

    def test_all_wordings(self):
        from itertools import product

        v = read(m.P / "versions.csv")
        z = v[(v.panel == "all") & (v.form == "main")]

        def scores(study, k):
            return (
                z[(z.study == study) & (z.molecule == k)]
                .sort_values("version")
                .cosine.to_numpy()
            )

        choices = list(product(range(7), repeat=3))
        vals = [
            np.column_stack(
                [
                    scores(study, k)[np.array(choices)[:, j]]
                    for j, k in enumerate([BD, FF, FP])
                ]
            )
            for study in m.PRIMARY
        ]
        b, p = vals
        caught = (b.argmax(1) == 0) & (p.argmax(1) == 2)
        self.assertEqual(caught.sum(), 81)
        self.assertEqual((caught & (b[:, 0] > 0) & (p[:, 2] > 0)).sum(), 29)
        y = read(m.P / "joint.csv").query("panel=='all' and form=='main'").iloc[0]
        self.assertEqual(y.both_first, 81)
        self.assertEqual(y.both_positive_first, 29)
        self.assertEqual(y.combinations, 343)


if __name__ == "__main__":
    unittest.main()

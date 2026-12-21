"""A style change cannot alter dose, drug name, structure or response definition."""

import unittest
from decimal import Decimal

import numpy as np

from iteration_scope import local_imports, require_local

with local_imports():
    import inhaler_plasma_eval as e
    from inhaler_plasma_eval import P, panel, pk
require_local(pk, e)


class TestPlasma(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scores = pk.checked()
        cls.anchor = pk.text.checked()

    def test_roundtrip(self):
        e.run(True)
        self.assertEqual(len(self.scores), 90)
        self.assertEqual(self.scores.entry.nunique(), 10)
        fixed = e.fixed(self.scores)
        self.assertEqual(fixed.groupby("style").picked.sum().tolist(), [1, 1])
        for _, g in self.scores.groupby(["base", "mcg"]):
            self.assertEqual(
                {Decimal(x.removesuffix(" uM")) for x in g.entry},
                {Decimal(str(g.um.iloc[0]))},
            )
            self.assertEqual(g.smiles.nunique(), 1)
            self.assertEqual(g.name.nunique(), 1)

    def test_direction(self):
        t = self.scores.copy()
        t.loc[t["style"] == "decimal", "score"] = -1.0
        t.loc[t["style"] == "scientific", "score"] = 2.0
        pair, summary = e.shifts(t, self.anchor)
        b = pair[pair.field == "score"]
        self.assertEqual(len(b), 45)
        self.assertTrue(b.sign_reversed.all())
        np.testing.assert_array_equal(b.notation_change, 3.0)
        self.assertTrue(b.direction_reversed.all())
        self.assertTrue(summary.loc[summary.field == "score", "larger"].sum() == 45)
        for key in ["smiles", "name", "entry"]:
            tmp = t.copy()
            tmp.loc[0, key] = tmp.loc[1, key] if key == "entry" else "changed"
            with self.assertRaises(ValueError):
                e.shifts(tmp, self.anchor)
        with self.assertRaises(ValueError):
            e.shifts(t.iloc[:-1], self.anchor)

    def test_grids(self):
        f = pk.read(P / "frequency.csv")
        z = pk.read(P / "winner_changes.csv")
        self.assertEqual(len(z), 8)
        for item in z.itertuples():
            self.assertEqual(
                item.same + item.switched, 2401 if item.form == "equal" else 343
            )
            u = f[
                (f.fp_mcg == item.fp_mcg) & (f.form == item.form) & (f.field == "score")
            ]
            self.assertEqual(len(u), 6)
            self.assertEqual(set(u.id), set(panel.IDS))
            self.assertEqual(u.groupby("style").wins.sum().tolist(), [item.orders] * 2)
            self.assertEqual(item.changed_original, u[u.canonical].id.nunique() > 1)
            for _, g in u.groupby("style"):
                i = g.mean_score.idxmin() if pk.BONE else g.mean_score.idxmax()
                self.assertEqual(g[g.mean_pick].index.tolist(), [i])
            self.assertLessEqual(
                (
                    u.groupby("id").wins.agg(lambda x: abs(x.iloc[1] - x.iloc[0])).sum()
                    / 2
                ),
                item.switched,
            )


if __name__ == "__main__":
    unittest.main()

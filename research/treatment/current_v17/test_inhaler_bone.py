"""Check clinical units, trial selection, chemistry and model sensitivity without a GPU."""

import json
import unittest

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import inhaler_bone_eval as grade
    import inhaler_text_eval as notation
    from inhaler_bone_eval import BD, BONE, FF, FP, rank, trial
    from inhaler_bone_rank import ROUND, P, panel, publish, read
require_local(grade, notation, trial, rank, panel)


class TestInhaler(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = trial.checked()
        _, _, cls.c = rank.frozen()
        cls.words = notation.x.checked()

    def test_freeze(self):
        self.assertEqual(
            json.loads((ROUND / "picks.json").read_bytes()), rank.picks(self.c)
        )
        self.assertEqual(rank.picks(self.c)[rank.NAMES[rank.MAIN]], [BD])
        self.assertEqual(grade.receipt(), json.loads(grade.RESULT.read_bytes()))
        self.assertEqual(notation.receipt(), json.loads(notation.SUMMARY.read_bytes()))
        truth, g, _, rules = grade.grade(self.t, self.c)
        self.assertEqual(len(truth), 3)
        self.assertEqual(
            set(truth[truth.outcome == "pass"].id), {BD} if BONE else {BD, FF, FP}
        )
        self.assertTrue(g.expected_random.eq(1 / 3 if BONE else 1).all())
        self.assertEqual(g.shape[0], len(rank.NAMES))
        self.assertEqual(
            rules.groupby("threshold").flag.sum().tolist(), [3, 2, 2, 1, 1, 0, 0, 0]
        )
        publish(ROUND / "outcomes.csv", truth, True)

    def test_patient_counts_and_intervals(self):
        v = grade.risks(self.t)
        e = v[v.trial == "NCT02465567"]
        z = e[
            (e.measure == "bone fracture")
            & (e.left == "add-on")
            & (e.right == "control")
        ].iloc[0]
        self.assertEqual(
            (z.left_count, z.left_n, z.right_count, z.right_n), (46, 2144, 44, 2125)
        )
        self.assertAlmostEqual(z.difference_per_100, 100 * (46 / 2144 - 44 / 2125))
        self.assertLess(z.lower, 0)
        self.assertGreater(z.upper, 0)
        np.testing.assert_allclose(
            grade.diff(44, 2125, 46, 2144), [-z.difference_per_100, -z.upper, -z.lower]
        )
        self.assertAlmostEqual(grade.diff(0, 2, 0, 2)[0], 0)
        with self.assertRaises(ValueError):
            grade.diff(1, 0, 2, 3)
        with self.assertRaises(ValueError):
            grade.diff(4, 3, 2, 3)
        pneumonia = e[
            (e.measure == "confirmed pneumonia")
            & (e.left == "add-on")
            & (e.right == "control")
        ].iloc[0]
        self.assertEqual((pneumonia.left_count, pneumonia.right_count), (90, 48))
        self.assertAlmostEqual(pneumonia.difference_per_100, 1.94, places=2)
        self.assertTrue(
            (v.lower <= v.difference_per_100).all()
            and (v.upper >= v.difference_per_100).all()
        )
        bad = self.t.copy()
        bad["people"] = self.t["people"].iloc[1:]
        with self.assertRaises(ValueError):
            grade.risks(bad)

    def test_recurrent_rates(self):
        _a, b = grade.validate(self.t)
        self.assertEqual(
            dict(zip(b.study, b.ratio, strict=True)),
            {"ETHOS": 0.76, "IMPACT": 0.75, "TORCH": 0.88},
        )
        g = self.t["rates"]
        severe = g[g.endpoint == "severe"]
        self.assertEqual(severe[severe.upper < 1].study.tolist(), ["IMPACT"])
        self.assertEqual(grade.doses(self.t).ratio.item(), 1)
        np.testing.assert_allclose(b.fewer_per_100_years, [34, 30, 12])
        bad = self.t.copy()
        bad["rates"] = g[g.id != BD]
        with self.assertRaises(ValueError):
            grade.validate(bad)
        bad["rates"] = pd.concat([g, b])
        with self.assertRaises(ValueError):
            grade.validate(bad)

    def test_hip_only(self):
        g, _ = grade.validate(self.t)
        h = g.set_index("id", verify_integrity=True)
        self.assertEqual(h.at[BD, "role"], "secondary")
        self.assertEqual(h.at[FF, "role"], "primary")
        self.assertAlmostEqual(h.at[FF, "annual"], -0.46)
        self.assertAlmostEqual(h.at[FP, "difference"], -1.1)
        self.assertAlmostEqual(h.at[FP, "annual"], -1.1 / 3)
        self.assertEqual(h.at[FP, "upper"], "")
        self.assertAlmostEqual(float(h.at[FP, "extra_slope"]), -0.30)
        bad = self.t["density"].copy()
        bad.loc[(bad.id == FP) & (bad.site == "hip"), "annual"] = -1.10
        with self.assertRaises(AssertionError):
            grade.validate(self.t | {"density": bad})
        with self.assertRaises(ValueError):
            grade.validate(self.t | {"density": g.iloc[1:]})

    def test_safety_bounds(self):
        b = trial.limits(self.t["reports"], self.t["safety"])
        publish(P / "bounds.csv", b, True)
        e = b[
            (b.trial == "NCT02465567") & (b.serious == "fracture") & (b.arm == "add-on")
        ].iloc[0]
        self.assertEqual((e.min_people, e.max_people), (4, 19))
        z = grade.serious(self.t)
        self.assertTrue((z.max_difference >= z.min_difference).all())
        self.assertEqual(len(self.t["trials"]), 7)
        self.assertEqual(self.t["trials"].trial.nunique(), 7)

    def test_same_molecule(self):
        panel_data = panel.frozen()
        self.assertEqual(len(panel_data), 20)
        self.assertEqual(
            panel_data.groupby("molecule").inchikey.nunique().to_dict(),
            {BD: 3, FF: 1, FP: 1},
        )
        v = self.words
        self.assertEqual(
            (len(v), v.smiles.nunique(), v.inchikey.nunique()), (35, 35, 5)
        )
        self.assertEqual(v.groupby("parent").tokens.nunique().max(), 1)
        q = v.copy()
        q.loc[q.index[1], "smiles"] = q.iloc[-1].smiles
        with self.assertRaises(ValueError):
            notation.x.verify_panel(q, panel_data)
        main = read(P / "diagnostics.csv")
        self.assertEqual(main.prompt_hash.nunique(), 168 if BONE else 84)
        self.assertTrue(main.confirmed.all())
        d = read(notation.P / "diagnostics.csv")
        self.assertEqual(d.prompt_hash.nunique(), 72 if BONE else 36)
        self.assertTrue(d.confirmed.all())

    def test_fixed_order_and_single_changes(self):
        r, g, m = notation.analyse(self.words)
        publish(notation.P / "frequency.csv", g, True)
        z = g[g.field == "score"]
        main = z[z.form == "main"]
        self.assertEqual(main.wins.tolist(), [39, 134, 170] if BONE else [170, 155, 18])
        self.assertEqual(
            z.groupby("form").wins.sum().to_dict(),
            dict(main=343, equal=2401, **{"22R": 343, "22S": 343}),
        )
        self.assertTrue((z.ties == 0).all())
        self.assertEqual(
            z[z.mean_pick & (z.form == "main")].id.item(), FP if BONE else FF
        )
        self.assertTrue((r.maximum >= r.minimum).all())
        turns = m[(m.field == "score") & (m.form == "main") & (m.changed == BD)]
        self.assertEqual((len(turns), turns.flipped.sum()), (6, 5 if BONE else 2))
        self.assertEqual(notation.choose(np.zeros((1, 3)))[1].item(), 0)
        with self.assertRaises(ValueError):
            notation.choose(np.array([[0, 1, np.nan]]))
        with self.assertRaises(ValueError):
            notation.analyse(self.words.iloc[:-1])

    def test_direct_enumeration(self):
        from itertools import product

        x = self.words[self.words.form == "main"]
        scores = [x[x.molecule == k].score for k in [BD, FF, FP]]
        wins = [0, 0, 0]
        for values in product(*scores):
            best = min if BONE else max
            wins[values.index(best(values))] += 1
        saved = read(notation.P / "frequency.csv")
        self.assertEqual(
            wins, saved[(saved.field == "score") & (saved.form == "main")].wins.tolist()
        )

    def test_levels(self):
        x = self.t["exposure"]
        np.testing.assert_allclose(
            x.mean_peak_pg_ml / x.molar_mass, x.peak_total_plasma_nm
        )
        self.assertTrue((x.ratio_1000nm > 600).all())
        np.testing.assert_allclose(x.ratio_1nm * 1000, x.ratio_1000nm)


if __name__ == "__main__":
    unittest.main()

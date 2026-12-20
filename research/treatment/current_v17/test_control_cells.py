import json
import unittest

import numpy as np
import pandas as pd

import control_choices as a
import control_eval as e
from control_inputs import OTHER, ROUND, P, read


class Controls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t, cls.g, cls.index, cls.v, cls.picks = a.locked()
        cls.summary = read(P / "summary.csv")
        cls.u = e.pairs(cls.t)

    def test_constant_inputs_and_blanks(self):
        self.assertEqual(self.v.shape, (731, 2, 6934))
        self.assertEqual(len(self.t), 72)
        self.assertEqual(self.t.family.nunique(), 67)
        for state in e.STATES:
            z = a.extract(self.index, self.v, self.t, state)
            data = self.index[self.index.state == state]
            for series in e.SERIES:
                k = data[
                    (data.id == "blank") & (data.target.isin(["both", series]))
                ].index.item()
                sel = self.t.series.eq(series)
                j = data.reset_index().set_index(["id", "target"])["index"]
                j = j.loc[
                    [(i, series if state == OTHER else "both") for i in self.t.id[sel]]
                ]
                np.testing.assert_array_equal(z[sel], self.v[j] - self.v[k])
        ix = self.index.copy()
        ix.loc[ix.id.ne("blank") & ix.state.eq(OTHER), "target"] = "both"
        with self.assertRaises(ValueError):
            a.extract(ix, self.v, self.t, OTHER)

    def test_pairing(self):
        t, u = self.t, self.u
        self.assertEqual(len(u), 241)
        x, y = t.iloc[u.left], t.iloc[u.right]
        self.assertTrue((x.family.to_numpy() != y.family.to_numpy()).all())
        for k in ["series", "dose_uM"]:
            np.testing.assert_array_equal(x[k], y[k])
        self.assertTrue((u.left < u.right).all())
        self.assertEqual(u.groupby("series").size().to_list(), [155, 86])
        ix = e.roll(t, np.random.default_rng(3))
        for k in ["series", "dose_uM"]:
            np.testing.assert_array_equal(t[k], t.iloc[ix][k])

    def test_equal_series_and_resampling(self):
        z = np.column_stack(
            [
                self.u.series.eq("ILD1").astype(float),
                self.u.series.eq("ILD2").astype(float),
            ]
        )
        b = e.resample(self.t, self.u, z, 200)
        self.assertGreater(len(b), 180)
        np.testing.assert_allclose(b, 0.5, rtol=0, atol=1e-14)
        toy = np.arange(len(self.t))[:, None].astype(float)
        np.testing.assert_array_equal(
            e.credits(self.u, toy, -toy), np.zeros(len(self.u))
        )
        np.testing.assert_array_equal(e.credits(self.u, toy, toy), np.ones(len(self.u)))
        np.testing.assert_array_equal(
            e.credits(self.u, toy * 0, toy), np.full(len(self.u), 0.5)
        )

    def test_full_paths_and_observed(self):
        u = read(P / "pairs.csv.gz")
        pd.testing.assert_frame_equal(self.u, u[self.u.columns], check_exact=True)
        for k in self.summary.query("subset=='All'").itertuples():
            f = f"{k.state} / {k.method} / {k.metric}"
            v = u.groupby("series")[f].mean()
            self.assertAlmostEqual(v.mean(), k.correct)
            self.assertAlmostEqual(v["ILD1"], k.ILD1)
            self.assertAlmostEqual(v["ILD2"], k.ILD2)
        gate = json.loads((P / "decisions.json").read_text())
        for method in a.METHODS:
            self.assertEqual(e.gate(self.summary, method), gate[method])
        calls = read(P / "calls.csv")
        self.assertEqual(calls.mismatch.sum(), 23)
        self.assertEqual(calls.prompt_hash.nunique(), 713)
        self.assertTrue(read(P / "shuffle.csv.gz").mean().between(0.47, 0.53).all())

    def test_every_shortlist(self):
        y = read(ROUND / "outcomes.csv").set_index("id", verify_integrity=True).outcome
        self.assertEqual(len(self.picks), 20)
        n = read(P / "ten.csv").set_index(["state", "method"], verify_integrity=True)
        for state in a.STATES:
            for j, k in enumerate(a.METHODS):
                selected = self.picks[a.line(state, j)]
                self.assertEqual(len(set(selected)), 10)
                self.assertEqual(
                    n.loc[(state, k), "direct_both"],
                    int((y.loc[selected] == "pass").sum()),
                )


if __name__ == "__main__":
    unittest.main()

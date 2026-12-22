"""Regression tests for complete starts, negative controls and transport checks."""

import unittest

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import stability_eval as e
require_local(e, e.v, e.f)
f, v = e.f, e.v


def example():
    x = f.m.freeze(True, False)
    q = v.queries(x)
    old = v.a.read(v.p.P / "individual.csv")
    shots = []
    counts = []
    slopes = []
    for arm, fold, seed in f.JOBS:
        rows = q[q.fold == fold]
        counts.append(
            {
                "arm": arm,
                "fold": fold,
                "seed": seed,
                "status": "ok",
                "saved": 4,
                "failed": "",
                "queries": len(rows),
            }
        )
        for step in f.STEPS:
            g = old[
                (old.arm == arm)
                & (old.fold == fold)
                & (old.seed == 22)
                & (old.step == step)
            ].set_index("trial")
            z = rows[v.ID].assign(
                arm=arm,
                seed=seed,
                step=step,
                line=rows.trial.map(g.line).fillna(0),
                neighbor=rows.trial.map(g.pred).fillna(0),
                center=0.0,
            )
            shots.append(z)
            slopes.append({"arm": arm, "fold": fold, "seed": seed, "step": step})
    table = pd.concat(shots, ignore_index=True)
    perm = (
        table[(table.arm == "molecule") & (table.panel == "main")][
            [*v.m.ID, "seed", "step"]
        ]
        .assign(**dict.fromkeys(e.PERM, 0.0))
        .reset_index(drop=True)
    )
    return (
        x,
        q,
        {
            "queries": q,
            "individual": table,
            "swaps": perm,
            "runs": pd.DataFrame(counts),
            "coefficients": pd.DataFrame(slopes),
            "controls": v.controls(x, q),
        },
    )


class Slope(unittest.TestCase):
    def test_recover(self):
        z = np.array(
            [[1.0, 0.0, 5.0], [0.0, 1.0, 1.0], [0.0, 0.0, 3.0], [1.0, 1.0, 3.0]]
        )
        for w in (None, np.arange(1, 5) / 10):
            r, d = v.slope(z, w)
            np.testing.assert_allclose(r, [2.0, -2.0], rtol=1e-12)
            self.assertGreater(d["smallest"], 0)
            self.assertGreaterEqual(d["condition"], 1)

    def test_degenerate(self):
        with self.assertRaises(ValueError):
            v.slope(np.ones((8, 3)))
        with self.assertRaises(ValueError):
            v.slope(np.array([[0.0, 1.0], [1.0, 0.0]]), np.array([0.7, 0.5]))

    def test_start(self):
        self.assertEqual(len(f.JOBS), 128)
        self.assertEqual(len(set(f.JOBS)), 128)
        self.assertTrue(set(f.SEEDS).isdisjoint(f.a.SEEDS))
        with self.assertRaises(ValueError):
            f.new(22, 4)
        with self.assertRaises(ValueError):
            f.new(1, 2)

    def test_seeds(self):
        mat = pd.DataFrame([[1.0, -1.0, 3.0, 1.0, 1.0, 1.0, 1.0, 1.0]], columns=e.SEEDS)
        y = dict(e.blocks(mat))
        self.assertEqual(y["pair1"][0], 0)
        self.assertEqual(y["combined"][0], 1)
        reduced = dict(e.blocks(mat.iloc[:, :7]))
        self.assertTrue(np.isnan(reduced["combined"][0]))
        self.assertTrue(np.isnan(reduced["pair4"][0]))
        self.assertEqual(reduced["first"][0], 1)

    def test_conditions(self):
        row = {
            "available": True,
            "gain": 10.0,
            "seeds": 6,
            "pairs": 3,
            "halves": 2,
            "worst_omission": -0.01,
            "upper": -0.001,
        }
        self.assertTrue(e.gate(row))
        for k, u in {
            "available": False,
            "gain": 9.999,
            "seeds": 5,
            "pairs": 2,
            "halves": 1,
            "worst_omission": 0,
            "upper": 0,
        }.items():
            self.assertFalse(e.gate(row | {k: u}))

    def test_small_sample(self):
        df = pd.DataFrame(
            {
                "panel": "main",
                "method": "mock",
                "unit": "pair",
                "step": 3000,
                "drug": ["a", "a", "b"],
                "family": ["a", "a", "b"],
                "trial": [1, 2, 3],
                "actual": [-2, 2, 3],
                "estimate": [0.0, 0.0, 3.0],
                "bias": [2.0, -2.0, 0.0],
                "error": [2.0, 2.0, 0.0],
                "correct": [0, 0, 1],
            }
        )
        _d, q = e.summaries(df)
        self.assertEqual(float(q.mae.iloc[0]), 1)
        self.assertEqual(q.hit_positive.iloc[0], 1)
        self.assertEqual(q.hit_negative.iloc[0], 0)
        df.loc[0, ["estimate", "error"]] = np.nan
        self.assertTrue(np.isnan(e.summaries(df)[1].mae.iloc[0]))
        with self.assertRaises(ValueError):
            e.summaries(pd.concat([df, df]))


class Inputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.x, cls.q, cls.t = example()

    def test_queries(self):
        self.assertNotIn("y", self.q)
        self.assertEqual(
            self.q.panel.value_counts().to_dict(), {"main": 40, "extra": 3, "active": 1}
        )
        df = self.x.copy()
        df.y = 1e6
        pd.testing.assert_frame_equal(v.queries(df), self.q)
        self.assertEqual(set(self.q[self.q.panel != "main"].trial), set(v.EXTRA))
        with self.assertRaises(ValueError):
            v.queries(df.assign(other=1))

    def test_signed_active(self):
        t = self.q
        r = t[t.panel == "active"].iloc[0]
        _, _, data = f.f.inputs(self.x, "molecule", r.fold)
        g = t[t.fold == r.fold].reset_index(drop=True)
        u = v.vectors(t, g, data, "generated")
        ref = t[t.drug == "tiotropium"].iloc[0]
        self.assertAlmostEqual(u[-1, 1] * data["sd"][1], r.generated - ref.generated)
        with self.assertRaises(ValueError):
            v.vectors(t, g.assign(y=0), data, "generated")
        with self.assertRaises(ValueError):
            v.vectors(t, g.assign(generated=0.5), data, "generated")

    def test_swap(self):
        q = self.q
        for fold in range(4):
            _, _, b = f.f.inputs(self.x, "molecule", fold)
            h = q[q.fold.eq(fold) & q.panel.eq("main")]
            x = v.rotate(q, h, b)
            np.testing.assert_array_equal(x[:, 0], b["query"][:, 1])
            self.assertEqual(x.shape, (len(h), 14))
            for drug in h.drug.unique():
                self.assertEqual(len(np.unique(x[h.drug == drug], axis=0)), 1)
        with self.assertRaises(ValueError):
            v.rotate(q, q, b)

    def test_ledger(self):
        e.panel(self.q, self.t)
        for n in ("runs", "individual", "swaps", "coefficients", "controls"):
            with self.assertRaises((ValueError, AssertionError, KeyError)):
                e.panel(self.q, self.t | {n: self.t[n].iloc[:-1]})

    def test_gate(self):
        z = pd.DataFrame(
            [
                {
                    "panel": "extra",
                    "method": m,
                    "unit": "combined",
                    "step": 0 if m == "origin" else 3000,
                    "drug": d,
                    "mae": float(m == "origin"),
                }
                for d in ("indacaterol", "ensifentrine")
                for m in ("molecule", "origin")
            ]
        )
        c = pd.DataFrame({"control": e.COMP, "required": True, "passed": True})
        rot = pd.DataFrame({"method": e.PERM, "passed": True})
        self.assertTrue(e.adjudicate(z, c, rot, 0)[1]["passed"])
        self.assertFalse(e.adjudicate(z, c, rot, 1)[1]["passed"])
        with self.assertRaises(ValueError):
            e.adjudicate(z, c, rot.iloc[1:], 0)
        for table in (rot, c):
            table.loc[1, "passed"] = False
            self.assertFalse(e.adjudicate(z, c, rot, 0)[1]["passed"])
            table.loc[1, "passed"] = True
        z.loc[z.drug.eq("indacaterol"), "mae"] = 0.0
        self.assertFalse(e.adjudicate(z, c, rot, 0)[1]["passed"])

    def test_pipeline(self):
        x = self.q[v.ID].assign(actual=np.where(np.arange(44) % 2 == 0, -1.0, 2.0))
        result, dec = e.grade(x, self.t)
        self.assertFalse(dec["passed"])
        self.assertEqual(len(result["rotations"]), 13)
        self.assertEqual(len(result["omissions"]), 60)
        self.assertEqual(len(result["transfer"]), 2)

    @unittest.skipUnless(e.LOCK.exists(), "Waiting for the new starts")
    def test_saved(self):
        q, _report = e.run(True)
        self.assertEqual(len(q["contrasts"]), 10)
        self.assertEqual(len(q["transfer"]), 2)


if __name__ == "__main__":
    unittest.main()

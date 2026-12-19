"""Regression checks for the training-only objective and group holdouts."""

import unittest

import numpy as np
import pandas as pd

import batch_control as bc
import batch_learn as bl
import batch_metadata as bm
import batch_score as bs
import matching_search as ms
import proposal_model as pm
from common import load, same


class WeakerAmount(unittest.TestCase):
    def test_minimum_must_follow_the_sum(self):
        x = np.array([[[0.0, 4.0]], [[4.0, 0.0]], [[1.0, 1.0]], [[1.0, 1.0]]])
        v = np.ones(2)
        batch = (x, np.ones(1), np.ones(1), np.array([["f1", "f2"]]))
        same((x[:2].min(0) - x[2:].min(0)) @ v, [-2.0])
        same(bc.margin(batch, v), [2.0])
        same(ms.accuracy(batch, v[None, :]), [1.0])

    def test_objective_gradient_and_orientation(self):
        rng = np.random.default_rng(782)
        x = rng.normal(size=(4, 35, 16))
        w = rng.uniform(0.1, 1, 35)
        w /= w.sum()
        y = rng.choice([-1.0, 1.0], 35)
        v = rng.normal(size=16)
        batch = x, y, w, None
        loss, g = bc.objective(batch, w, v, True)
        answer = bc.margin(batch, v)
        self.assertAlmostEqual(loss, w @ (answer - y) ** 2 + 0.1 * (v @ v))
        flipped = (x[[2, 3, 0, 1]], -y, w, None)
        opposite, grad = bc.objective(flipped, w, v, True)
        self.assertAlmostEqual(loss, opposite)
        same(g, grad)
        fd = [
            (bc.objective(batch, w, v + t) - bc.objective(batch, w, v - t)) / 2e-6
            for t in np.eye(16) * 1e-6
        ]
        np.testing.assert_allclose(g, fd, rtol=0, atol=5e-8)
        _, info = bc.descend(batch, w, v)
        self.assertLess(info["after"], info["before"])
        self.assertTrue(0 < info["updates"] <= 40)

    def test_tie_at_smaller_amount(self):
        batch = (
            np.array([[[1.0, 3.0]], [[1.0, 7.0]], [[0.0, 1.0]], [[0.0, 9.0]]]),
            np.array([-1]),
            None,
            None,
        )
        _, g = bc.objective(batch, np.ones(1), np.array([1.0, 0.0]), True)
        same(g, [4.2, 8.0])
        with self.assertRaises(ValueError):
            bc.norm(np.zeros(3))

    def test_no_shared_family_in_training_pair(self):
        t = bc.truth()[bc.TYPES[0]]["examples"]
        a, n = bc.directions(t, 22, False)
        self.assertEqual(set(a), {bc.ORIGINAL})
        self.assertEqual(n, [])
        same(a[bc.ORIGINAL], ms.fitted(t, 22))
        x, y, w, f = t
        with self.assertRaises(ValueError):
            bc.directions((x, y, w, f[:, [0, 0]]))

    def test_known_signal_and_null(self):
        self.assertTrue(bl.controls())
        scores = load(bc.CONTROL / "results.csv")
        t = scores[scores.form.eq(bc.ALIGNED) & scores.method.isin([ms.DIRECT, ms.GAN])]
        self.assertEqual(len(t), 6)
        self.assertEqual(set(t.seed), {0, *pm.SEEDS})
        self.assertTrue(t.in_range.all())
        self.assertTrue(t[t.study.eq(bc.TYPES[0])].accuracy.ge(0.85).all())
        self.assertTrue(t[t.study.eq(bc.TYPES[1])].accuracy.between(0.46, 0.54).all())


class BatchGroups(unittest.TestCase):
    def test_stable_assignment(self):
        x = [
            frozenset(k)
            for k in ("abc", "def", "gj", "ac", "bc", "bc", "abc", "def", "abc")
        ]
        a, p = bm.groups(x, 3)
        b, q = bm.groups(x[::-1], 3)
        self.assertEqual(p, q)
        self.assertEqual(a, b[::-1])
        self.assertEqual(a[-1], a[0])
        for k in range(3):
            self.assertEqual(
                p[k], frozenset.union(*(v for z, v in zip(a, x, strict=True) if z == k))
            )
        with self.assertRaises(ValueError):
            bm.groups([x[0]] * 8, 3)

    def test_plate_and_well_checks(self):
        rows = pd.DataFrame(
            {
                "key": ["A", "A", "B"],
                "pert_dose": [1, 1, 1],
                "rna_plate": ["x_a_1", "x_b_2", "x_a_1"],
            }
        )
        self.assertEqual(list(bm.prefixes(rows)), ["x", "x", "x"])
        for t in (pd.concat([rows, rows]), rows.assign(rna_plate=" ")):
            with self.assertRaises(ValueError):
                bm.prefixes(t)

    def test_exclusion_at_both_levels_in_both_channels(self):
        for d, n in (("copd", 2503), ("osteo", 2633), ("alz", 20)):
            f = bc.OUT / d
            s = load(f / "support.csv")
            m = load(f / "masks.csv")
            p = load(f / "pairs.csv")
            self.assertEqual(s.comparisons.sum(), n)
            self.assertTrue(s.overlap.eq(0).all())
            self.assertTrue(p.target_overlap.eq(4).all())
            self.assertEqual(len(s), 6)
            for group, rows in p.groupby("block"):
                pre = set().union(*[set(v.split("|")) for v in rows.prefixes])
                counts = s.set_index("block").loc[group]
                self.assertEqual(int(counts.comparisons), len(rows))
                self.assertEqual(counts.prefixes, "|".join(sorted(pre)))
                self.assertEqual(int(counts.rows), int(m[str(group)].sum()))


class ComparisonCoverage(unittest.TestCase):
    def test_explicit_missing_bounds(self):
        table = pd.DataFrame({"q": [1.0, np.nan, 0.0, 0.5], "r": [0.5, 1, 0, 0]})
        a, b = list(bs.bounds(table, [0.1, 0.2, 0.3, 0.4], {}))
        same([a["lower"], a["upper"], b["lower"], b["upper"]], [0.3, 0.5, 0.25, 0.25])
        self.assertEqual(a["missing"], 1)
        with self.assertRaises(ValueError):
            list(bs.bounds(table, np.ones(4), {}))

    def test_tied_observation_and_absent_fit(self):
        obs = pd.DataFrame({"order": [-1, 1, 1, 0]})
        t = pd.DataFrame({"Mean": [-1, 0, -1, 1], "Median": [0, 1, -1, 1]})
        z = bs.credit(obs, [t], ["x"], {"x": [bc.ORIGINAL]}, "order")
        same(z["x Mean"], [1.0, 0.5, 0.0, np.nan])
        self.assertTrue(z.iloc[-1].isna().all())
        self.assertTrue(z.filter(like="ParticleGAN").isna().all().all())
        with self.assertRaises(ValueError):
            bs.credit(obs, [t.iloc[::-1]], ["x"], {"x": [bc.ORIGINAL]}, "order")

    def test_both_seeds_and_both_simple_and_direct_beaten(self):
        forms = {"r": bc.FORMS}
        meta = {
            "disease": "mock",
            "panel": bs.ANY,
            "weight": "drugs",
            "comparisons": 10,
            "total": 10,
            "families": 36,
            "complete": True,
        }
        vals = {k: np.full(101, 0.5) for k in bs.columns("r", bs.methods(bc.FORMS))}
        for seed in pm.SEEDS:
            vals["r " + bl.name(bc.ALIGNED, ms.GAN, seed)][:] = 0.6

        def decide(a, meta=meta):
            diffs = pd.DataFrame(bs.contrast(meta, a, forms, True))
            return bs.conclusions(diffs, forms).set_index("form").loc[bc.ALIGNED]

        yes = decide(vals)
        self.assertTrue(yes.credit and yes.prefer and yes.better_fit)
        self.assertFalse(decide(vals, dict(meta, families=29)).credit)
        self.assertFalse(decide(vals, dict(meta, complete=False)).credit)
        vals["r " + bl.name(bc.ORIGINAL, ms.DIRECT)][:] = 0.7
        self.assertFalse(decide(vals).credit)
        vals["r " + bl.name(bc.ALIGNED, ms.GAN, 22)][:] = 0.54
        self.assertFalse(decide(vals).prefer)


if __name__ == "__main__":
    unittest.main()

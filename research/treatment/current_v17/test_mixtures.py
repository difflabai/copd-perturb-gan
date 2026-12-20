"""Toy controls and archive checks for the fixed-size proposal search."""

import unittest

import numpy as np

import mixture_rules as v


class MixtureTests(unittest.TestCase):
    def setUp(self):
        self.keys = v.m.FEATURES
        self.groups = [self.keys] * 8

    def test_starts_masks_and_projection(self):
        a, keep = v.starts(self.keys, self.groups, [])
        np.testing.assert_array_equal(a[:16], np.eye(16))
        np.testing.assert_allclose(v.project(a, keep), a, atol=1e-15)
        b, mask = v.starts(self.keys, self.groups, [self.keys[0], self.keys[-1]])
        self.assertEqual(b.shape, (64, 16))
        for bank in [
            b,
            v.project(np.linspace(-10, 6, 32).reshape(2, 16), mask),
            v.fresh(np.random.default_rng(4), 50, mask),
        ]:
            self.assertTrue((bank[:, ~mask] == 0).all())
            self.assertTrue((bank >= 0).all())
            np.testing.assert_allclose(bank.sum(1), 1)
        with self.assertRaises(ValueError):
            v.starts(self.keys, self.groups, ["invalid"])
        with self.assertRaises(ValueError):
            v.project(np.full_like(a, np.nan), keep)

    def test_deterministic_ties_and_held_order(self):
        rng = np.random.default_rng(302)
        a, keep = v.starts(self.keys, self.groups, [])
        x = rng.normal(size=(72, 16))
        z = rng.normal(size=(30, 16))
        # One input has the exact order. A tie cannot replace the winner.
        task = np.where(x[:, 0, None] > x[:, 0])

        def toy(examples, seed, arm):
            self.assertEqual(arm, "v21-linear")
            self.assertEqual((24, 16), examples.shape)
            return {
                "status": "completed",
                "steps": [{"step": 1200, "raw": examples.tolist()}],
            }

        w, _, r = v.proposals(x, task, z, a, keep, toy)
        np.testing.assert_array_equal(w[v.PG], a[0])
        self.assertFalse(r.accepted.any())
        w2, _, _ = v.proposals(x, task, -z, a, keep, toy)
        np.testing.assert_array_equal(w2[v.PG], w[v.PG])
        # Every unrelated ordering is equally likely under independent labels.
        score = v.utilities(
            a[:1], x, (np.r_[task[0], task[1]], np.r_[task[1], task[0]])
        )
        self.assertAlmostEqual(float(score[0]), 0.5)


class HeldFamilyTests(unittest.TestCase):
    def test_shared_fit_neutralizes_the_missing_mean(self):
        import vote_fit as f

        m = f.m
        n = 14
        rng = np.random.default_rng(721)
        y = rng.permutation(n) - 6.5
        all_ids = np.arange(n)
        kernels = {k: np.ones((n, n)) for k in m.FEATURES}
        single = [
            m.fit(
                kernels[m.CHEM], all_ids[all_ids != k], y[all_ids != k], np.array([k])
            )[0]
            for k in all_ids
        ]
        self.assertAlmostEqual(float(np.corrcoef(single, y)[0, 1]), -1.0)
        delta, i, j = f.conditional(all_ids, all_ids, y, kernels, {})
        self.assertEqual(len(delta), n * (n - 1) // 2)
        self.assertTrue(np.all(delta == 0))
        u, ab = f.examples(delta, y, i, j)
        np.testing.assert_array_equal(m.m.quality(u, ab), np.full(16, 0.5))

    def test_excludes_both_entire_families(self):
        import vote_fit as f

        n = 9
        rng = np.random.default_rng(10)
        ix = np.arange(n)
        fam = ix // 2
        y = rng.normal(size=n)
        z = f.m.cosine(rng.normal(size=(n, 4)))
        inputs = {k: z for k in f.m.FEATURES}
        d, i, j = f.conditional(ix, fam, y, inputs, {})
        self.assertTrue(np.all(fam[i] != fam[j]))
        y[fam < 2] += 100
        alt, *_ = f.conditional(ix, fam, y, inputs, {})
        ok = (fam[i] < 2) & (fam[j] < 2)
        self.assertEqual(ok.sum(), 4)
        np.testing.assert_array_equal(alt[ok], d[ok])
        self.assertTrue((d[ok] != 0).any())

    def test_development_holdouts(self):
        import vote_fit as f

        t, z, q = f.frozen()
        self.assertEqual(t.family.nunique(), 67)
        self.assertEqual(
            q.groupby(["rule", "state", "fraction"]).size().unique().tolist(), [10]
        )
        self.assertEqual(
            q.groupby(["rule", "state", "fraction", "fold"]).size().unique().tolist(),
            [5],
        )
        for k in range(2):
            tr, te = f.data.split(t, k, 1)
            self.assertFalse(set(t.family.iloc[tr]) & set(t.family.iloc[te]))
            self.assertFalse(set(t.series.iloc[tr]) & set(t.series.iloc[te]))
            self.assertEqual(len(tr), [20, 45][k])
        self.assertEqual(len(z), 432)
        h = f.s.table(f.ROOT / "evaluation.csv")
        x = h[h.state.eq("mean") & h.fraction.eq(1)].set_index("rule")
        self.assertEqual(
            x.loc[
                [
                    f.MAIN,
                    f.f.MAIN,
                    "Panel RNA",
                    "Chemical structure",
                    "Paired / Forced ParticleGAN",
                ],
                "hits",
            ].tolist(),
            [5, 4, 8, 7, 8],
        )
        self.assertEqual(x.at[f.MAIN, "plausible_and_stable"], 1)
        self.assertTrue(x.two_levels.eq(0).all())


if __name__ == "__main__":
    unittest.main()

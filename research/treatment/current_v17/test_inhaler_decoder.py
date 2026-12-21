"""Numerical and identity tests for the inhaler panels and culture comparison."""

import itertools
import unittest

import numpy as np
import pandas as pd

from iteration_scope import local_imports

with local_imports():
    import inhaler_cultures as c
    import inhaler_evaluate as e
    from inhaler_evaluate import P, dec, read


class Tests(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(17)

    def test_blank_and_seed(self):
        v = self.rng.normal(size=(3, 9, 7))
        a = dec.contrast(v)
        np.testing.assert_allclose(
            a, (v[:, 2:] - v[:, :2].mean(1, keepdims=True)).mean(0), rtol=0, atol=1e-12
        )
        np.testing.assert_allclose(
            a, dec.contrast(v + self.rng.normal(size=(3, 1, 7))), atol=1e-12
        )
        np.testing.assert_allclose(
            dec.contrast(v, "no_blank", 127), v[[0, 2], 2:].mean(0)
        )
        with self.assertRaises(ValueError):
            dec.contrast(v, "test", 127)
        with self.assertRaises(ValueError):
            dec.contrast(v, "both", 105)

    def test_two_batches(self):
        a, b = [f"key{j}" for j in range(27)], list(dec.ADD)
        h = ["blank1", "blank2"]
        x = np.arange(54).reshape(27, 2)
        y = np.arange(18).reshape(9, 2) + 100
        order = b + list(reversed(a))
        result = dec.merged(h + a, x, h + b + a[:7], y, order)
        alt = dec.merged(h + a, x, h + b + a[:7], y, order, True)
        np.testing.assert_array_equal(result, np.vstack([y[:2], x[::-1]]))
        np.testing.assert_array_equal(alt[-7:], y[2:][::-1])
        with self.assertRaises(ValueError):
            dec.merged(h + a, x, h + b + a[:7], y, order[:-1])
        with self.assertRaises(ValueError):
            dec.merged(h + a, x, h + a[:9], y, order)

    def test_repeat_tie(self):
        x = self.rng.normal(size=(7, 12))
        keys = list("abcdefg")
        rows = dec.repeated(x, x, keys, "state", "rule", "seed")
        self.assertTrue(all(r["unique_match"] for r in rows))
        rows = dec.repeated(x, x * 0, keys, "state", "rule", "seed")
        self.assertFalse(any(r["unique_match"] for r in rows))
        self.assertEqual(c.permute(np.ones((7, 7)))["closest"], 0)

    def test_centering(self):
        x = self.rng.normal(size=(7, 30))
        y = self.rng.normal(size=(7, 30))
        a = c.id_match(x, y)
        np.testing.assert_allclose(a, c.id_match(x + 10, y - 100), atol=1e-12)
        b = dec.repeated(x, y, list("abcdefg"), "state", "rule", "seed")
        np.testing.assert_allclose(a.diagonal(), [r["centered"] for r in b], atol=1e-12)

    def test_identification(self):
        for k, n in [(4, 24), (7, 5040)]:
            q = c.permute(np.eye(k))
            self.assertEqual(
                [q[v] for v in ("closest", "rank", "ties", "permutations", "at_least")],
                [k, 1, 1, n, 1],
            )
            self.assertEqual(c.permute(np.eye(k)[::-1])["closest"], k % 2)
            u = c.permute(np.ones((k, k)))
            self.assertEqual((u["ties"], u["at_least"]), (n, n))
        with self.assertRaises(ValueError):
            c.permute(np.ones((3, 4)))

    def test_gram_to_direct(self):
        x = self.rng.normal(size=(6, 2, 37))
        y = self.rng.normal(size=(2, 37))
        w = self.rng.dirichlet(np.ones(6), 40)
        m = c.pair_matrix(w, x, y)
        for i, r in enumerate(w):
            a = np.einsum("d,dng->ng", r, x)
            tab = np.corrcoef(np.r_[a, y])[:2, 2:]
            np.testing.assert_allclose(tab, m[i], rtol=0, atol=1e-12)
            self.assertAlmostEqual(
                c.assignment(tab), np.mean(np.diag(tab)) - np.mean(np.diag(tab[::-1]))
            )
        with self.assertRaises(ValueError):
            c.pair_matrix(w, x * 0, y)

    def test_swap(self):
        x = self.rng.normal(size=(6, 2, 27))
        y = x.mean(0)
        observed = c.test_swaps(x, y)
        perm = []
        for h in itertools.product([0, 1], repeat=6):
            v = np.stack(
                [x[i, ::-1] if flip else x[i] for i, flip in enumerate(h)]
            ).mean(0)
            mat = np.corrcoef(np.r_[v, y])[:2, 2:]
            perm.append(c.assignment(mat))
        self.assertEqual(
            observed, sum(abs(v) >= abs(perm[0]) - 1e-12 for v in perm) / 64
        )
        self.assertEqual(c.test_swaps(x, y[::-1]), observed)

    def test_single_gene(self):
        x = self.rng.normal(size=97)
        y = self.rng.normal(size=(29, 97))
        y[3, :] = 0
        y[3, 18] = 1
        drop = e.omissions(x, y, 18, 3)
        self.assertTrue(np.isnan(drop[:, 18]).all())
        for i in range(len(x)):
            if i == 18:
                continue
            direct = np.corrcoef(np.delete(np.vstack([x, y]), i, axis=1))[0, 1:]
            np.testing.assert_allclose(drop[:, i], direct, atol=2e-12, rtol=0)
        with self.assertRaises(ValueError):
            e.omissions(x, y, 18, 4)
        with self.assertRaises(ValueError):
            e.omissions(x, y, 21, 3)

    def test_paired(self):
        x = np.linspace(-1, 1, 5000)
        r = e.difference((2, x + 1), (1, x))
        self.assertAlmostEqual(r["low"], 1.0)
        self.assertAlmostEqual(r["high"], 1.0)
        with self.assertRaises(ValueError):
            e.difference((0, x[:-1]), (1, x))

    def test_fixed_budget(self):
        scores = read(P / "summary.csv")
        self.assertEqual(len(scores), 1296)
        self.assertTrue(scores["rank"].between(1, scores.n).all())
        self.assertEqual(scores.unavailable_genes.sum(), 8)
        skipped = scores[scores.unavailable_genes.gt(0)]
        self.assertEqual(set(skipped.removed_gene), {"STAP2"})
        self.assertEqual(set(skipped.method), {"projected.no_blank"})
        self.assertFalse(skipped.passed.any())
        self.assertEqual(set(scores.n), {9, 29})
        t = read(P / "ranks.csv.gz")
        k = ["method", "panel", "study", "sample"]
        self.assertEqual(len(t), int(scores.n.sum()))
        self.assertTrue(t.groupby(k).drug.nunique().eq(t.groupby(k).n.first()).all())
        self.assertFalse(t.duplicated([*k, "rank"]).any())
        self.assertEqual(len(read(P / "responses.csv")), 99)
        self.assertEqual(len(read(P / "repeats.csv")), 336)

    def test_decision(self):
        scores = read(P / "summary.csv")
        compared = read(P / "differences.csv")
        pd.testing.assert_frame_equal(
            e.grade(scores, compared), read(P / "studies.csv")
        )
        self.assertFalse(e.grade(scores, compared).passed.any())
        ok = scores.assign(passed=True)
        better = compared.assign(low=1)
        self.assertTrue(e.grade(ok, better).passed.all())
        better.loc[better.versus.eq("generated.short"), "low"] = 0
        self.assertFalse(e.grade(ok, better).passed.any())

    def test_cell_reports(self):
        a, b, p, _, t, r = [read(c.ROOT / name) for name in c.FILES]
        self.assertEqual([len(v) for v in (a, b, p, t, r)], [300, 150, 30, 38, 96])
        self.assertTrue(a["rank"].between(1, 29).all())
        self.assertEqual(set(p.n_donors), {6})
        self.assertTrue(r.permutations.eq(5040).all())
        self.assertTrue(r.at_least.between(1, 5040).all())
        self.assertEqual(set(t.people), {11, 36})
        self.assertTrue(p.swap_p.between(2 / 64, 1).all())

    def test_donor_and_participant_weights(self):
        import inhaler_resample as r

        x = self.rng.normal(size=(36, 83))
        y = self.rng.normal(size=(6, 83))
        w = self.rng.normal(size=(15, 36))
        w = w - w.mean(1, keepdims=True)
        z = self.rng.dirichlet(np.ones(6), 15)
        a = r.paired(x, y, w, z)
        b = [np.corrcoef(i @ x, j @ y)[0, 1] for i, j in zip(w, z, strict=True)]
        np.testing.assert_allclose(a, b, atol=2e-12, rtol=0)
        with self.assertRaises(ValueError):
            r.paired(x, y, w, z[:-1])
        with self.assertRaises(ValueError):
            r.paired(x, y * 0, w, z)

    def test_independent_donor_draws(self):
        import inhaler_resample as r

        a = read(r.OUT)
        self.assertEqual(len(a), 8)
        self.assertTrue(a.draws.eq(5000).all())
        self.assertTrue(a.loc[a.profiles.str.contains("donors"), "donors"].eq(6).all())
        self.assertTrue(a.loc[a.profiles.str.contains("BEAS"), "donors"].eq(0).all())
        self.assertEqual(
            a.groupby("study").stable.sum().to_dict(), {"DISARM": 1, "Healthy": 4}
        )
        np.testing.assert_allclose(a.gap, a.bud - a.form, atol=1e-13)
        self.assertTrue((a.stable == ((a.bud_low > 0) & (a.gap_low > 0))).all())


if __name__ == "__main__":
    unittest.main()

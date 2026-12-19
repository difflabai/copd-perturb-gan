"""Check isolation, weighting, controls and exact decision semantics."""

import unittest

import numpy as np
import pandas as pd

import gemma_features as gf
import matching_inputs as mi
import matching_pairs as mp
import matching_search as ms
from common import PINS, load, same


class TrainingInputs(unittest.TestCase):
    def setUp(self):
        self.dev = pd.DataFrame(
            {
                "key": ["a", "a", "b", "c"],
                "family": ["u", "u", "u", "v"],
                "inchikey": ["a", "a", "b", "c"],
                "pert_dose": [1, 2, 1, 2],
                "fold": [0, 0, 0, 1],
                "label": [1, 2, 3, 4],
            }
        )
        self.test = pd.DataFrame(
            {"key": ["k"], "family": ["w"], "inchikey": ["k"], "fold": [-1]}
        )

    def test_isolation(self):
        mi.disjoint(self.dev, self.test)
        for k in ("key", "family", "inchikey"):
            with self.assertRaises(ValueError):
                mi.disjoint(self.dev, self.test.assign(**{k: self.dev.iloc[0][k]}))
        with self.assertRaises(ValueError):
            mi.disjoint(self.dev, self.test.assign(label=0))

    def test_no_join_across_drugs(self):
        design = pd.DataFrame(
            {"low": [1, 1], "high": [2, 2], "lines": ["x|y|z", "x|y|z|m"]}
        )
        # b and c supply different amounts. They cannot create a matching drug.
        lines = pd.DataFrame(
            [
                (a, b, k)
                for a, b in self.dev[gf.LEVEL].itertuples(index=False)
                for k in ["x", "y", "z"]
            ],
            columns=[*gf.LEVEL, "line"],
        )
        counts = mi.common_support(
            design, self.dev.assign(family=["u", "u", "v", "v"]), lines
        )
        np.testing.assert_array_equal(counts, [[1, 1, 1], [1, 1, 0]])

    def test_cross_fitting(self):
        rng = np.random.default_rng(4)
        x = pd.DataFrame(
            {
                "fold": np.repeat([0, 1, 2, 3, 4, -1], 3),
                "label": rng.normal(size=18),
                "family": range(18),
            }
        )
        x.loc[x.fold.lt(0), "label"] = np.nan
        states = {k: rng.normal(size=(len(x), 12)) for k in gf.NETWORK}
        baseline = gf.stack(x, states)
        for j in range(5):
            mask = x.fold.eq(j)
            b = x.copy()
            b.loc[mask, "label"] += 10
            changed = gf.stack(b, states)
            same(changed.loc[mask, mi.REP], baseline.loc[mask, mi.REP])
            if j >= 3:
                earlier = x.fold.between(0, j - 1)
                same(changed.loc[earlier, mi.REP], baseline.loc[earlier, mi.REP])
            self.assertFalse(
                np.allclose(
                    changed.loc[x.fold.lt(0), mi.REP],
                    baseline.loc[x.fold.lt(0), mi.REP],
                )
            )

    def test_nested_families(self):
        x = pd.DataFrame(
            {
                "family": np.repeat(np.arange(200), 2).astype(str),
                "fold": np.repeat(np.arange(200) % 5, 2),
            }
        )
        entry = mi.nested("copd", x)
        self.assertEqual(entry.groupby(x.family).nunique().max(), 1)
        for pct in mi.PCTS:
            self.assertEqual((entry <= pct).sum(), 4 * pct)
        y = x.sample(frac=1, random_state=4)
        same(entry, mi.nested("copd", y).reindex(x.index))

    def test_physical_repeats(self):
        dev = pd.DataFrame(
            [
                (k, s, k, 0, y, z)
                for k, u in [("a", [(0, 1), (1, 3)]), ("b", [(1, 2), (3, -1)])]
                for s, (y, z) in enumerate(u, 1)
            ],
            columns=["key", "pert_dose", "family", "fold", "first", "later_direct"],
        )
        lines = pd.DataFrame(
            [
                (k, s, v)
                for k, s in dev[gf.LEVEL].itertuples(index=False)
                for v in "abcd"
            ],
            columns=[*gf.LEVEL, "line"],
        )
        design = pd.Series(
            [1], index=pd.MultiIndex.from_tuples([(1, 2)], names=mp.DOSES)
        )
        out = mp.metadata(dev, lines.iloc[:-1], design, (0,))
        self.assertEqual(out.lines.item(), "a|b|c")
        self.assertEqual(out.initial.item(), -1)
        self.assertEqual(out.later.item(), 1)
        self.assertEqual(out.minimum.item(), 1)
        with self.assertRaises(ValueError):
            mp.metadata(dev, lines.iloc[:-2], design, (0,))
        with self.assertRaises(ValueError):
            mp.metadata(dev.assign(family="same"), lines, design, (0,))

    def test_weights(self):
        t = pd.DataFrame(
            {
                "a": list("abcde"),
                "b": ["z"] * 5,
                "low": [1, 1, 1, 1, 2],
                "high": [3] * 5,
                "lines": ["x|y|z"] * 5,
                "family_a": ["u", "v", "u", "s", "w"],
                "family_b": ["v", "u", "w", "w", "v"],
                "minimum": [1, -1, 1, 0, 1],
            }
        )
        design = pd.Series(
            [3, 1, 2],
            index=pd.MultiIndex.from_tuples([(1, 3), (2, 3), (1, 6)], names=mp.DOSES),
        )
        p, covered, n = mp.weight(t, design)
        self.assertEqual((covered, n), (4, 2))
        same(p.weight, [0.1875, 0.1875, 0.375, 0.25])

    def test_actual_data(self):
        for d in PINS:
            x, test = mi.inputs(d)
            prior, old = mi.inputs(d, True)
            a = load(mi.OUT / d / "coverage.csv.gz")
            self.assertGreater(len(x), len(prior))
            self.assertTrue((a.old_three <= a.lines_three).all())
            self.assertTrue((a.lines_three <= a.full_three).all())
            self.assertTrue((a.full_three <= a.full_amounts).all())
            self.assertTrue((a.full_all <= a.full_three).all())
            self.assertTrue(old[mi.hr.INDEX].equals(test[mi.hr.INDEX]))
            self.assertFalse(set(x.key) & set(test.key))
            self.assertTrue(x.prior_n.ge(0).all())
            self.assertTrue(x.prior_n.le(x.n).all())
            p = load(mi.OUT / d / "learning.csv")
            self.assertEqual(list(p.percent), list(mi.PCTS))
            self.assertEqual(p.rows.max(), len(x))
            self.assertTrue((p.families.diff().dropna() > 0).all())


class Scoring(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(34)
        x = self.rng.normal(size=(4, 400, 16))
        y = np.sign(
            np.minimum(x[0, :, 0], x[1, :, 0]) - np.minimum(x[2, :, 0], x[3, :, 0])
        )
        self.batch = (x, y, np.ones(400) / 400, np.arange(800).reshape(400, 2))

    def test_positive_and_null(self):
        truth = np.eye(16)[0]
        w = np.stack([truth, np.zeros(16)])
        same(ms.accuracy(self.batch, w), [1, 0.5])
        x, y, weights, fam = self.batch
        # Reverse the outcome. Negating a score would also swap its weaker amount.
        same(ms.accuracy((x, -y, weights, fam), w), [0, 0.5])
        null = (
            np.concatenate([x, x], axis=1),
            np.r_[y, -y],
            np.tile(weights / 2, 2),
            np.vstack([fam, fam]),
        )
        same(ms.accuracy(null, self.rng.normal(size=(24, 16))), np.full(24, 0.5))
        fit = ms.fitted(self.batch)
        self.assertGreater(ms.accuracy(self.batch, fit)[0], 0.85)

    def test_sign_after_sum(self):
        x, y, w, fam = self.batch
        x = np.zeros_like(x)
        # min of sums is 3 vs 2, while sum of minima is zero vs 2.
        x[0, :, 0] = 3
        x[1, :, 1] = 3
        x[2:, :, :2] = 1
        same(ms.accuracy((x, np.ones_like(y), w, fam), np.ones((1, 16))), [1])

    def test_rank_by_index_when_tied(self):
        w = np.tile(np.eye(16)[0], (24, 1))
        _, out = ms.choice(None, dict.fromkeys(mp.STAGES, self.batch), w)
        self.assertEqual(out["index"], 0)
        self.assertEqual(out["kept"], "0|1|2|3")

    def test_family_multiplier(self):
        x, y, w, fam = self.batch
        shared = np.tile([0, 1], (len(w), 1))
        b = ms.fitted((x, y, w, shared), 22)
        same(b, np.repeat(ms.fitted(self.batch), 24, axis=0))
        v = ms.fitted(self.batch, 22)
        self.assertGreater(v.std(axis=0).max(), 0.01)
        same(v, ms.fitted(self.batch, 22))
        self.assertLessEqual(np.abs(v).max(), 1)
        same(v, ms.fitted((x, y, w, fam[:, ::-1]), 22))

    def test_archived_control(self):
        for d in PINS:
            for seed in ms.pm.SEEDS:
                x, ex, before, order, saved = ms.pf.inputs(
                    ms.pf.folder(d, "full"), seed
                )
                new = ms.examples(x, None, "rows", seed)
                np.testing.assert_array_equal(ex, new)
                name, presented = ms.order(d, seed, new)
                self.assertEqual(name, order)
                np.testing.assert_array_equal(before, presented)
                controls = ms.controls(ex, np.zeros_like(ex), seed)
                for method, source in (
                    ("Gaussian", "Gaussian"),
                    ("Uniform", "uniform"),
                    ("Starting examples", "starting examples"),
                ):
                    w = controls[method]
                    same(w, saved.loc[saved.source.eq(source), gf.COLS])
                    same(ms.choice(x, None, w)[0], ms.prev.choose(x, w)[0])


if __name__ == "__main__":
    unittest.main()

"""Donor, comparison and trial controls for the whole-lung transfer test."""

import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

import lung_data as ld
import lung_drugs as dr
import lung_score as ls
import lung_trials as lt


class LungTests(unittest.TestCase):
    def test_diagnosis_counts(self):
        g = dr.load(ld.ROOT / "groups.csv")
        for k, n in ld.N.items():
            self.assertEqual(tuple(g[g.source.eq(k)].sort_values("group").n), n)
        self.assertEqual(g.missing_fev.sum(), 2)
        self.assertEqual(len(dr.load(ld.ROOT / "genes.csv")), 12209)

    def test_strata(self):
        y = np.array([0, 1, 0, 0, 1, 1, 1, 1, 0])
        with patch.object(ls, "REPS", 14):
            w = ls.weights(y, True)
        np.testing.assert_allclose(w.sum(axis=2), 1)
        self.assertEqual(w.shape, (2, 15, len(y)))
        for k in (0, 1):
            np.testing.assert_array_equal(w[k][:, y != k], 0)
            n = (y == k).sum()
            np.testing.assert_allclose(w[k, 0, y == k], 1 / n)
            np.testing.assert_allclose(w[k] * n, np.round(w[k] * n))

    def test_severe_filter(self):
        x = {
            "label": np.array([0, 1, 1, 1, 1, 1, 1]),
            "stage": np.array([np.nan, 0, 1, 2, 3, 4, np.nan]),
        }
        np.testing.assert_array_equal(ls.subset(x, True), [0, 4, 5])

    def test_training_only(self):
        rng = np.random.default_rng(747)
        y = np.arange(70) % 2
        x = rng.normal(size=(70, 300))
        genes = np.arange(300).astype(str)
        a = np.arange(48)
        b = np.arange(48, 70)
        sp, mu, cols = ld.create(x, y, a, b, genes, "check")
        x[b, 0] += 10**4
        alt, mean, choice = ld.create(x, y, a, b, genes, "check")
        np.testing.assert_array_equal(cols, choice)
        np.testing.assert_array_equal(mu, mean)
        np.testing.assert_array_equal(sp.coord[a], alt.coord[a])
        np.testing.assert_array_equal(sp.dual, alt.dual)

    def test_mse_identity(self):
        rng = np.random.default_rng(747)
        x = rng.random((26, 301))
        v = rng.random(301)
        with patch.object(ls, "REPS", 26):
            w = ls.weights(np.arange(26) % 2, True)
        mse = ls.gene_error(x, w)(v)
        np.testing.assert_allclose(mse, (((w[1] - w[0]) @ x - v) ** 2).mean(axis=1))

    def test_correlation_uses_available_people_and_reranks(self):
        rng = np.random.default_rng(4)
        y = np.arange(36) % 2
        x = rng.normal(size=36)
        t = {
            "label": y,
            "age": np.arange(36) + 50,
            "male": rng.integers(0, 2, len(y)),
            "fev": rng.integers(20, 100, len(y)).astype(float),
        }
        t["fev"][5] = np.nan
        with patch.object(ls, "REPS", 20):
            n, a, _ = ls.clinical(x, t, np.arange(len(y)), True, True)
            ids = ls.sample(y, True)[1]
        self.assertEqual(n, 17)
        for j, q in enumerate(ids):
            take = q[q != 5]
            self.assertAlmostEqual(a[j], spearmanr(x[take], -t["fev"][take]).statistic)

    def test_empty_response_and_missing_target(self):
        u = np.eye(2)
        np.testing.assert_array_equal(dr.cosine(np.zeros(2), u), 0)
        np.testing.assert_allclose(dr.cosine(np.array([-1, 0]), u), [1, 0])
        with self.assertRaises(ValueError):
            dr.cosine(np.zeros(2), u * 0)
        x = pd.DataFrame(
            np.ones((1, len(dr.LABELS))), index=["ADRB2"], columns=list(dr.LABELS)
        )
        t = dr.rank_targets(dr.predictions(x))
        self.assertTrue(t.available.any())
        self.assertTrue((t.loc[~t.available, list(dr.LABELS)] == 0).all().all())

    def test_frozen_lists_and_tie_scoring(self):
        frames, z = dr.frozen()
        self.assertEqual(len(z), 42)
        for panel, t in frames.items():
            self.assertEqual(len(t), dr.COUNT[panel])
            for m in dr.methods(panel):
                k = dr.SLOTS[panel]
                hard, w = lt.allocate(t[m], t.parent, k)
                self.assertAlmostEqual(k, w.sum())
                self.assertEqual(set(t.parent[hard == 1]), set(dr.order(t, m, k)))

    def test_same_unresolved_study_cancels(self):
        h = np.array([0, 1, 1])
        alt = np.array([1, 0, 1])
        y = np.array([0, 1, np.nan])
        self.assertEqual(lt.limits(y, h, alt), (1, 1))
        self.assertEqual(lt.limits(y, h, h), (0, 0))

    def test_repeat_decisions(self):
        lt.run(True)
        t = dr.load(ls.RESULT / "decision.csv")
        self.assertFalse(t.passed.any())
        self.assertTrue(t[ld.FIRST + "_fev"].all())
        self.assertTrue(t.direction_limit.all())


if __name__ == "__main__":
    unittest.main()

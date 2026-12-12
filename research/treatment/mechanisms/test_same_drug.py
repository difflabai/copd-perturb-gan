"""Cross-context controls, synthetic examples and coverage, with no held RNA."""

import unittest

import numpy as np
import pandas as pd

from same_drug import (
    MAIN,
    MEAN,
    OBS,
    PAIRS,
    RULES,
    SEP,
    SEP_OBS,
    D,
    Q,
    aligned,
    chemical,
    interaction,
    loaded,
    matched,
    overlap,
    predict_pair,
    select,
    statistics,
)


class TestMatching(unittest.TestCase):
    def test_anchor(self):
        a = pd.DataFrame(
            {
                "key": ["a", "b", "c"],
                "test": [False, True, True],
                "family": ["x", "y", "y"],
            }
        )
        b = a.iloc[[2, 0, 1]]
        f, idx = aligned(a, b)
        self.assertEqual(f.key.to_list(), list("abc"))
        np.testing.assert_array_equal(idx[1], [1, 2, 0])
        with self.assertRaises(ValueError):
            aligned(a, pd.concat([a, a]))
        with self.assertRaises(AssertionError):
            aligned(a, a.assign(test=False))
        with self.assertRaises(ValueError):
            aligned(a.assign(family="x"), a.assign(family="x"))

    def test_real_shared_structures(self):
        base = {s: loaded(s) for s in ("copd", "osteo", "alz")}
        inputs = {s: chemical(s, base[s]) for s in base}
        for pair in PAIRS:
            t, ix = overlap(pair, base)
            chem = matched(
                *(select(inputs[k], j) for k, j in zip(pair, ix, strict=True))
            )
            self.assertEqual(chem["assay"].shape, (3, len(t), 16))


class TestInteraction(unittest.TestCase):
    def setUp(self):
        self.rng = r = np.random.default_rng(731)
        self.chem = {
            "fingerprint": r.integers(0, 2, (10, 12)),
            "chemberta": r.normal(size=(10, 8)),
            "assay": r.normal(size=(3, 10, 5)),
        }
        self.a = {
            name: r.normal(size=(10, 12)) for name in ("separate", "direct", "prefix")
        }
        self.b = {name: r.normal(size=(10, 12)) for name in self.a}
        self.ya = r.normal(size=(6, 18))
        self.yb = r.normal(size=(6, 18))
        self.tr = np.arange(6)
        self.te = np.arange(6, 10)

    def fit(self, a=None, b=None, ya=None, yb=None):
        return predict_pair(
            self.chem,
            a or self.a,
            b or self.b,
            self.tr,
            self.te,
            self.ya if ya is None else ya,
            self.yb if yb is None else yb,
        )[0]

    def test_reversed_pair(self):
        f = self.fit()
        g = self.fit(self.b, self.a, self.yb, self.ya)
        self.assertEqual(tuple(f), RULES)
        for k in f:
            np.testing.assert_allclose(f[k], -g[k], atol=1e-12)

    def test_cancel_shared_identity(self):
        f = self.fit()
        common = self.rng.normal(size=(10, 12))
        a, b = [{k: w + common for k, w in x.items()} for x in (self.a, self.b)]
        g = self.fit(a, b)
        for k in (MAIN, OBS, D, Q):
            np.testing.assert_allclose(f[k], g[k], atol=1e-12)
        self.assertGreater(np.max(abs(f[SEP] - g[SEP])), 1e-4)

    def test_unchanged_state(self):
        f = self.fit(self.a, self.a)
        for k in (D, Q):
            np.testing.assert_allclose(f[k], f[MEAN], atol=1e-12)
        self.assertEqual(statistics(self.a, self.a)[1]["identical"], 10)

    def test_measured_substitution(self):
        a, b = [dict(x, separate=x["direct"]) for x in (self.a, self.b)]
        f = self.fit(a, b)
        for k, r in [(MAIN, OBS), (D, Q), (SEP, SEP_OBS)]:
            np.testing.assert_array_equal(f[k], f[r])

    def test_context_matters(self):
        f = self.fit()
        for k, r in [(MAIN, OBS), (D, Q), (SEP, SEP_OBS)]:
            self.assertGreater(np.max(abs(f[k] - f[r])), 1e-4)

    def test_kernel_psd_and_split(self):
        x, y = self.rng.normal(size=(2, 6, 4))
        k = interaction(x @ x.T, y @ y.T)
        self.assertGreaterEqual(np.linalg.eigvalsh(k).min(), -1e-9)
        self.te = np.arange(5, 10)
        with self.assertRaises(ValueError):
            self.fit()

    def test_test_compounds_do_not_change_one_another(self):
        f = self.fit()
        self.a["separate"][-1] *= 1e4
        g = self.fit()
        for key in f:
            np.testing.assert_allclose(f[key][:-1], g[key][:-1], atol=1e-12)

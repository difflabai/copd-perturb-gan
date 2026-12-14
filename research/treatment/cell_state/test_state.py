import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from features import (
    ARMS,
    METHODS,
    Bench,
    Panel,
    joint,
    kernels_fit,
    reduce_vectors,
    text_kernel,
    unpack,
)
from score_state import paired


class CellTest(unittest.TestCase):
    def test_word_preservation(self):
        x = np.array([0, 0.25, -1.0, 0.5, 4.0], dtype="<f4")
        bits = (x.view("<u4") >> 16).astype("<u2")
        np.testing.assert_equal(unpack(bits), x)

    def test_cell_interaction(self):
        rng = np.random.default_rng(42)
        x = rng.random((9, 2, 20))
        offset = rng.random((1, 2, 20))
        raw = {
            "reference": x,
            "direct": x + offset,
            "conditional": x,
            "separate": x.copy(),
        }
        raw["separate"][1, 1, 3] += 1
        out = reduce_vectors(raw)
        np.testing.assert_allclose(out["observed"], 0, atol=1e-13)
        np.testing.assert_array_equal(out["conditional"], np.zeros((8, 20)))
        self.assertEqual(np.count_nonzero(out["separate"]), 1)
        self.assertAlmostEqual(out["separate"][1, 3], 1)

    def test_text_counts_independent(self):
        t = pd.DataFrame(
            {
                "name": ["abc", "xyz", "wxyz"],
                "smiles": ["CC", "C", "CO"],
                "um": [1, 1, 5],
            }
        )
        a = text_kernel(t)
        b = text_kernel(t.iloc[:2])
        np.testing.assert_allclose(a[:2, :2], b, atol=1e-12)

    def test_no_contrast(self):
        sim = np.eye(7)
        np.testing.assert_array_equal(joint(sim, sim * 0), sim)
        mats = {k: sim for k in ARMS}
        w = kernels_fit(sim, mats, np.arange(4), np.arange(4, 7))
        self.assertEqual(len(w), len(METHODS))
        np.testing.assert_allclose(w.sum(2), 1)

    def test_blind_family(self):
        rng = np.random.default_rng(97)
        x = rng.uniform(size=(13, 6))
        x /= np.linalg.norm(x, axis=1, keepdims=True)
        sim = x @ x.T
        keys = np.array(list("abcdefghijklm"))
        g = np.array(list("aaabbcdeffghi"))
        t = pd.DataFrame(
            {"key": keys, "name": keys, "family": g, "number": keys, "quality": "ok"}
        )
        panel = Panel(keys, g, (sim,))
        yes = np.ones(len(keys), bool)
        feat = [{k: sim for k in ARMS}] * 2
        test = Bench(
            "copd",
            Path("."),
            "main",
            panel,
            t,
            yes,
            rng.normal(size=(13, 2)),
            yes,
            {},
            feat,
            None,
        )
        first = test.order()
        test.y[:3] += 1000.0
        second = test.order()
        stage = [a.set_index(["rule", "key"]).sort_index() for a in (first, second)]
        mine = stage[0].index.get_level_values(1).isin(keys[:3])
        np.testing.assert_allclose(
            stage[0].score[mine], stage[1].score[mine], atol=1e-12
        )
        self.assertTrue(first.groupby("rule").selected.sum().eq(5).all())
        joined = first.assign(label=first.key.isin(["a", "g"]).astype(float))
        self.assertEqual(len(paired(joined)), len(METHODS))


if __name__ == "__main__":
    unittest.main()

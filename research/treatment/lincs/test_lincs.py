import unittest
from pathlib import Path

import h5py
import numpy as np
import pandas as pd

from catalogue import align, parent_key
from extract import select
from rank import BASE, Experiment, Panel, family_graph, feature_kernel, weights
from signature import mean_lines, nearest, unit


class TestContracts(unittest.TestCase):
    def test_parent(self):
        self.assertEqual(parent_key("CCCCC(=O)[O-].[Na+]"), parent_key("CCCCC(=O)O"))
        self.assertEqual(parent_key("CCCCO.CCCCNC"), "")
        self.assertNotEqual(parent_key("CC[C@@H](O)C"), parent_key("CC[C@H](O)C"))

    def test_ambiguous_connectivity(self):
        k = parent_key("CC[C@@H](O)C")
        kk = parent_key("CC[C@H](O)C")
        uns = parent_key("CCC(O)C")
        t = pd.DataFrame({"key": [k, uns]})
        lib = pd.DataFrame({"key": [k, kk], "pert_id": ["x", "y"]})
        self.assertEqual(align(t, lib).quality.tolist(), ["exact", "missing"])
        self.assertEqual(
            align(t, lib.iloc[:1]).quality.tolist(), ["exact", "connectivity"]
        )

    def test_read_non_adjacent(self):
        with h5py.File("no_file.h5", "w", driver="core", backing_store=False) as h:
            a = np.arange(77).reshape(11, 7)
            d = h.create_dataset("data", data=a, chunks=(4, 2))
            rows = np.array([0, 3, 8, 9, 10])
            np.testing.assert_equal(select(d, rows), a[rows])
            with self.assertRaises(AssertionError):
                select(d, rows[::-1])

    def test_dose_tie_keeps_all_repeats(self):
        s = pd.DataFrame(
            {
                "key": list("aaaab"),
                "cell_iname": list("xxxzz"),
                "pert_dose": [0.5, 0.5, 2, 4, 2],
                "sig_id": list("ABCDE"),
            }
        )
        self.assertEqual(nearest(s, 1).sig_id.tolist(), list("ABDE"))
        self.assertEqual(nearest(s, 5).sig_id.tolist(), list("CDE"))

    def test_equal_lines(self):
        x = unit([[2, 0], [8, 0], [0, 1]])
        np.testing.assert_allclose(mean_lines(x, [0, 0, 1]), [0.5, 0.5])
        np.testing.assert_equal(unit(np.zeros(2)), np.zeros(2))

    def test_transitive(self):
        from kernels import families

        x = np.array([[1, 0.6, 0.1], [0.6, 1, 0.25], [0.1, 0.25, 1.0]])
        self.assertEqual(len(set(families(["a", "b", "c"], x, ["", "C", "C"]))), 1)

    def test_stereo_same_family(self):
        p = ["CC[C@H](O)C", "CC[C@@H](O)C", "c1ccccc1"]
        s = pd.DataFrame({"parent": p, "key": [parent_key(x) for x in p]})
        x, g = family_graph(s)
        self.assertEqual(g[0], g[1])
        self.assertNotEqual(g[0], g[2])
        self.assertEqual(x[0, 1], 1.0)

    def test_train_scaling(self):
        x = np.arange(18, dtype=float).reshape(6, 3)
        a = feature_kernel(x, np.arange(4))
        x[5] = 1e4
        b = feature_kernel(x, np.arange(4))
        np.testing.assert_equal(a[:5, :5], b[:5, :5])
        np.testing.assert_allclose(b[:4].mean(axis=0), 0, atol=1e-11)

    def test_intercept_constant(self):
        u = np.eye(5)
        w = weights(u, u, np.zeros((5, 5)), np.arange(3), np.array([3, 4]))
        self.assertEqual(len(w), len(BASE))
        np.testing.assert_allclose(w.sum(2), 1)
        for k in ("plus_v17", "plus_separate", "plus_empirical"):
            np.testing.assert_equal(w[BASE.index("mix")], w[BASE.index(k)])

    def test_group_holdout(self):
        r = np.random.default_rng(11)
        x = unit(r.uniform(size=(9, 5)))
        m = x @ x.T
        q = np.array(list("abcdefghi"))
        fam = np.array(list("aaabcdeef"))
        panel = Panel(q, fam, (m,))
        t = pd.DataFrame(
            {"key": q, "name": q, "family": fam, "number": q, "quality": "exact"}
        )
        fit = np.ones(9, bool)
        y = r.normal(size=(9, 2))
        levels = [(m, r.normal(size=(9, 5))), (m, r.normal(size=(9, 5)))]
        e = Experiment(
            "copd", Path("."), "main", panel, t, fit, y, fit, {}, levels, None
        )
        pred, a = e.predict()
        e.y[:3] += 1000
        new, b = e.predict()
        pd.testing.assert_frame_equal(a, b)
        np.testing.assert_allclose(new[:, :3, :], pred[:, :3, :], atol=1e-12)
        self.assertTrue(np.all(a.n_fit[:3] == 6))
        e.available = fit & (fam != "a")
        e.test = ~e.available
        p, _ = e.predict()
        e.y[:3] = -999.0
        p2, _ = e.predict()
        np.testing.assert_equal(p, p2)


if __name__ == "__main__":
    unittest.main()

"""Run the full analysis on synthetic pairs without opening the treated series."""

import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from benchmark import NAMES
from evaluate import (
    Q,
    checked_probes,
    compare,
    learned,
    match_arrays,
    metric,
    panel_scores,
    projections,
    report,
    ridge,
    split,
)


class Checks(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(10)
        self.v = self.rng.normal(size=(8, 19))
        self.y = self.rng.normal(size=(8, 19))
        self.genes = pd.Index([f"K{i}" for i in range(19)], name="gene")

    def test_split(self):
        ids = []
        for _, train, test in split():
            ids.extend(test)
            self.assertFalse(set(train) & set(test))
            self.assertEqual(len(train), 6)
        self.assertEqual(ids, list(range(8)))

    def test_ridge(self):
        _, train, test = next(split())
        a = ridge(self.v, self.y, train, test)
        b = self.y.copy()
        b[test] = 999
        np.testing.assert_allclose(ridge(self.v, b, train, test), a)
        np.testing.assert_allclose(
            ridge(self.v * 100 + 288, self.y - 2, train, test), a - 2
        )
        with self.assertRaises(AssertionError):
            ridge(self.v, self.y, train, train)

    def test_perfect(self):
        f = pd.DataFrame(
            {
                p + "_" + n: self.y[0] * np.log(2.0)
                for p, _, _ in split()
                for n in NAMES
            },
            index=self.genes,
        )
        truth = np.broadcast_to(self.y[0], (8, 19))
        a, b = panel_scores(f, self.genes, truth)[Q]
        np.testing.assert_allclose(a, 1.0)
        np.testing.assert_allclose(b, 0.0, atol=1e-12)
        c, d = metric(truth, 0.0)
        self.assertTrue(np.isnan(c).all())
        np.testing.assert_allclose(d, 1.0)

    def test_sign(self):
        qc = compare(np.ones(8), np.zeros(8))
        self.assertEqual(
            (qc["mean"], qc["lower"], qc["upper"], qc["pair_wins"]), (1.0, 1.0, 1.0, 4)
        )
        v = pd.DataFrame(self.v.T, index=self.genes)
        t = v + 2
        with patch(
            "evaluate.directions",
            return_value={
                "positive": pd.Series(-1.0, index=self.genes),
                "negative": pd.Series(1.0, index=self.genes),
            },
        ):
            result, df, closer = projections(v + 5, v - 5, v, t)
        self.assertEqual(result.closer_sign.tolist(), [8, 0])
        self.assertEqual(result.signflip_count.tolist(), [2, 2])
        self.assertTrue((df["mean"] > 0).all())
        self.assertEqual(closer.donor_wins.tolist(), [8, 0])

    def test_common_probes(self):
        a, b = pd.Index(["one", "two"]), pd.Index(["extra", "two", "one"])
        self.assertEqual(checked_probes(a, b, a), 1)
        with self.assertRaises(ValueError):
            checked_probes(a, b, b)
        with self.assertRaises(ValueError):
            checked_probes(a, b[:-1], a[:0])

    def test_fingerprint(self):
        a = pd.DataFrame(self.v.T, index=self.genes)
        z = match_arrays(a, a.iloc[:, ::-1] + 1)
        self.assertEqual(
            (z["correct_best"], z["correct_reverse"], z["exact_normalized_columns"]),
            (8, 8, 0),
        )

    def test_panels(self):
        fits, curve = learned(self.v, self.y)
        self.assertEqual(len(curve), 9)
        for _, train, test in split():
            np.testing.assert_allclose(
                fits["mean"][test].mean(0), self.y[train].mean(0)
            )
        fake = pd.DataFrame(
            {
                p + "_" + n: self.rng.normal(size=19)
                for p, _, _ in split()
                for n in NAMES
            },
            index=self.genes,
        )
        lincs = pd.DataFrame(
            {
                g + "_" + n: self.rng.normal(size=19)
                for g, opts in [
                    ("all", [v for v in NAMES if v != "apigenin"]),
                    ("lung", [v for v in NAMES if v != "apigenin"][:4]),
                ]
                for n in opts
            },
            index=self.genes,
        )
        x, r, c, t = report(
            {"cap_320": fake, "cap_8192": fake},
            lincs,
            fits,
            self.y,
            np.array([False] * 3 + [True] * 5),
        )
        self.assertEqual(len(t), 2)
        self.assertEqual(set(r.panel), {"seven", "eight", "lung"})
        self.assertEqual(r.scope.nunique(), 6)
        self.assertEqual(len(x), 33)
        self.assertEqual(set(c.measure), {"cosine", "error_reduction"})


if __name__ == "__main__":
    unittest.main()

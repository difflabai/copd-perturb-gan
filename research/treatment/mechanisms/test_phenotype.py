"""Bounded historical hit counting and exact uniform reference on synthetic rows."""

from itertools import combinations
from unittest import TestCase

import numpy as np
import pandas as pd

from phenotype import chance, formation, later, select5


class TestFunctions(TestCase):
    def test_formation(self):
        v = formation(
            [1.0, 0.99, np.nan, 2.0, 1.0],
            [0.8, 1.0, 0.79, 0.8, np.nan],
            [0.8, np.nan, 0.9, 0.799, 0.9],
        )
        np.testing.assert_array_equal(v, ["pass", "fail", "fail", "fail", "unknown"])

    def test_partial_repeat(self):
        np.testing.assert_array_equal(
            later(np.array([2, 0, 1, 1, 0]), np.array([2, 2, 2, 3, 1])),
            ["pass", "fail", "unknown", "fail", "unknown"],
        )
        with self.assertRaises(ValueError):
            later(np.array([3]), np.array([2]))

    def test_law(self):
        from itertools import product

        a = np.array([[1, 0], [0, 1], [0, 0], [1, 1], [1, 0], [1, 1]])
        rows = pd.DataFrame(
            {
                "inchi": list("aabbccddeeff"),
                "outcome": np.where(a.ravel(), "pass", "fail"),
            }
        )
        v = [
            sum(a[i, j] for i, j in zip(ix, level, strict=True))
            for ix in combinations(range(6), 5)
            for level in product([0, 1], repeat=5)
        ]
        np.testing.assert_allclose(chance(rows), np.bincount(v, minlength=6) / len(v))

    def test_same_parent(self):
        rows = pd.DataFrame(
            {
                "inchi": list("aabbccddeeff"),
                "id": list("ABCDEFGHIJKL"),
                "eligible": True,
            }
        )
        with self.assertRaises(ValueError):
            select5({"x": list("ABCDE")}, rows)
        self.assertEqual(len(select5({"x": list("ACEGI")}, rows)), 5)

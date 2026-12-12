"""Synthetic checks for references and aggregate clinical comparisons."""

import unittest

import numpy as np
import pandas as pd

from cultures import add_on, cos, keyed, logged
from pilaster import calculate, comparisons, counts_in, difference


class Audits(unittest.TestCase):
    def test_ratios(self):
        g = pd.DataFrame(
            [
                {
                    "cohort": "test",
                    "grade": "severe",
                    "arm": k,
                    "n": 20,
                    "events": e,
                    "once": o,
                    "twice": t,
                    "more": h,
                    "any_printed": o + t + h,
                    "years": years,
                }
                for k, e, o, t, h, years in [
                    ("1600", 11, 3, 2, 1, 19.0),
                    ("3200", 10, 4, 3, 0, 18.0),
                    ("placebo", 9, 4, 1, 1, 20.0),
                ]
            ]
        )
        u = calculate(g)
        self.assertEqual(u.repeats.tolist(), [5, 3, 3])
        w = comparisons(u)
        self.assertAlmostEqual(w.at[0, "events_gap_per100py"], 100 * (11 / 19 - 9 / 20))
        g.at[0, "events"] = 9
        with self.assertRaises(ValueError):
            calculate(g)

    def test_labels(self):
        self.assertEqual(counts_in(">2 groups 2 (1.0) 1 (<0.1) 5 (2.5)"), [2, 1, 5])
        with self.assertRaises(ValueError):
            counts_in("1 (1.0) 3 (3.0)")

    def test_bounds(self):
        _, a, b = difference(3, 6, 1, 7)
        _, c, d = difference(1, 7, 3, 6)
        np.testing.assert_allclose([a, b], [-d, -c])
        self.assertTrue(a < 0 and b > 0)
        with self.assertRaises(ValueError):
            difference(5, 3, 1, 7)

    def test_scale(self):
        x = pd.DataFrame([[0.0, 150.0], [300.0, 0.0]])
        for scale in ["tpm", "plier"]:
            np.testing.assert_allclose(logged(x, scale), np.log2(1 + x))
        np.testing.assert_allclose(logged(x, "rma"), x)
        np.testing.assert_allclose(logged(x, "count").sum(axis=1), np.log2(1000001))
        x.iloc[1] = 0
        with self.assertRaises(ValueError):
            logged(x, "count")
        self.assertTrue(np.isnan(cos([0, 0], [1, 2])))

    def test_add_on(self):
        sim = pd.DataFrame(
            {
                "Vehicle": [1.0],
                "drug": [3.0],
                "A": [4.0],
                "B": [6.0],
                "A + RNO": [3.0],
                "B + RNO": [5.0],
            }
        )
        a, b, c = add_on(sim, "drug", ["A", "B"])
        self.assertEqual([a.item(), b.item(), c.item()], [-1, 2, 4])

    def test_accessions(self):
        metadata = {
            "geo_accession": [["m", "n"]],
            "characteristics_ch1": [["k: 0", "k: 1"]],
        }
        frame = pd.DataFrame([[2], [4]], index=["r", "q"])
        _, ordered = keyed(metadata, frame, ["q", "r"])
        self.assertEqual(ordered.loc["m", 0], 4)
        with self.assertRaises(ValueError):
            keyed(metadata, frame, ["q", "q"])


if __name__ == "__main__":
    unittest.main()

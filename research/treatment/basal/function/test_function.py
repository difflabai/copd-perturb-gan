import os
import unittest
from pathlib import Path

import numpy as np

from function import bounds, cytokines, dose, figures, gap, staining, ter


class Functional(unittest.TestCase):
    def test_extremes(self):
        self.assertEqual(
            bounds([2, 3], [1, 4], 0),
            {"worst_count": 1, "best_count": 1, "allocations": 2},
        )
        self.assertEqual(
            bounds([1, 2], [2, 2], 1),
            {"worst_count": 0, "best_count": 2, "allocations": 2},
        )
        self.assertEqual(bounds([2, 3], [3, 4], 0)["worst_count"], 1)

    def test_fraction(self):
        self.assertEqual(gap([6, 2, 5]), 0.75)
        self.assertEqual(gap([6, 2, 6]), 1)
        self.assertAlmostEqual(gap([6, 2, 1]), -0.25)

    def test_labels(self):
        summary = staining().groupby("marker")
        for _, rows in summary:
            self.assertEqual(rows.gates.tolist(), [6, 6, 6])
            a, b = rows.approximate_mean.values, rows.table1_mean.values
            self.assertEqual(np.sign(a[2] - a[1]), np.sign(b[2] - b[1]))

    @unittest.skipUnless(
        "AIR" in os.environ, "Set AIR to the directory containing both original PDFs"
    )
    def test_figure_readings(self):
        f1, f4, s1 = figures(Path(os.environ["AIR"]))
        stats, dots = ter(f1)
        self.assertEqual(dots.groupby("group").size().tolist(), [6] * 3)
        self.assertEqual(stats.worst_count.dropna().tolist(), [5, 5, 5])
        self.assertTrue(stats.fraction.between(0.70, 0.80).all())
        self.assertEqual(cytokines(f4).shape[0], 6)
        cells = dose(s1)
        for name, values in [("TER", [40, 175, 575, 570]), ("LDH", [0.12] * 4)]:
            take = cells[
                (cells.measure == name) & (cells.group_or_nominal_uM == "normal")
            ]
            np.testing.assert_allclose(
                take.estimate.values, values, atol=8 if name == "TER" else 0.02
            )


if __name__ == "__main__":
    unittest.main()

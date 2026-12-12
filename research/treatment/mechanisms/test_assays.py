"""Confirm the manifest boundary and the interpretation of approximate growth plots."""

from unittest import TestCase

import numpy as np
import pandas as pd

from airway_repeat import bar, sign, slope
from growth import A549, cell_ids


class Identifiers(TestCase):
    def data(self):
        labels = (
            [A549]
            + [str(i) for i in range(577)]
            + ["CONTROL_BARCODE_" + str(i) for i in range(1, 11)]
        )
        x = pd.DataFrame({"depmap_id": "NA", "ccle_name": "NA"}, index=labels)
        x.loc[A549] = [A549, "A549_LUNG"]
        return x

    def test_preserve_all(self):
        table = self.data()
        self.assertEqual(len(cell_ids(table)), 578)
        with self.assertRaises(ValueError):
            cell_ids(table.drop(index=A549))
        with self.assertRaises(ValueError):
            cell_ids(table.drop(index="CONTROL_BARCODE_9"))
        table.loc["CONTROL_BARCODE_4", "depmap_id"] = "cell"
        with self.assertRaises(ValueError):
            cell_ids(table)


class TestFigures(TestCase):
    def test_orders(self):
        self.assertEqual(sign(3, 0, 6), "unresolved")
        self.assertEqual(sign(-3, -4, -1), "higher at 0.5")
        self.assertEqual(sign(3, 2, 8), "higher at 5")
        with self.assertRaises(ValueError):
            sign(2, 3, 5)

    def test_contrast(self):
        x = np.zeros((179, 40, 3))
        x[65:150, 10:22, 1] = 100
        self.assertEqual(bar(x, 16), 65)
        with self.assertRaises(ValueError):
            bar(x, 16, threshold=160)

    def test_line(self):
        x = np.zeros((720, 521, 3))
        x[350:357, 399:443] = 100
        x[50:55, 410:412] = 100
        v, err, n = slope(x, np.ones(3) * 100, 399, 443)
        self.assertLess(err, 0.01)
        self.assertGreater(n, 35)
        np.testing.assert_allclose(v, 353.0, atol=0.01)

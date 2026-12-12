"""Small artificial diagrams and eligibility edge cases for the S1B reader."""

import tempfile
import unittest
from pathlib import Path

import numpy as np

from measure import (
    HERE,
    LABELS,
    assess,
    compare,
    evaluate,
    fractions,
    marks,
    read,
    save,
)


class TestDiagram(unittest.TestCase):
    def graph(self):
        m = np.zeros((391, 578))
        for y in range(11, 367, 71):
            m[y - 1 : y + 2, 26:35] = 1
        x = 64 + 43 * np.arange(12)
        for i, c in enumerate(x):
            m[:9, c - 1 : c + 2] = 1
            y = 153 + (i % 2) * 71
            m[y, c - 16 : c + 17] = 1
            m[y - 17 : y + 17, c - 2 : c + 3] = 1
        return m

    def test_axis(self):
        m = self.graph()
        v = fractions(m, 0.375)
        self.assertEqual(len(v), 12)
        self.assertEqual([(d["name"], d["um"]) for d in v], LABELS)
        self.assertAlmostEqual(v[5]["fraction"], 0.60)
        self.assertAlmostEqual(v[4]["fraction"], 0.40)
        self.assertAlmostEqual(v[5]["one_point"], 1 / (355 * 0.375), places=6)
        self.assertAlmostEqual(v[5]["vs_vehicle_pp"], 0)
        with self.assertRaises(ValueError):
            fractions(m[::-1], 0.375)
        with self.assertRaises(ValueError):
            marks(np.zeros(10), 1)

    def test_lines(self):
        m = self.graph()
        m[44, 64 - 15 : 64 + 16] = 1
        with self.assertRaises(ValueError):
            fractions(m, 0.375)
        m = self.graph()
        m[30:345, 50:80] = 0
        with self.assertRaises(ValueError):
            fractions(m, 0.375)

    def test_disruption(self):
        high = {"fraction": 0.40, "one_point": 0.008}
        low = {"fraction": 0.6, "one_point": 0.008}
        self.assertEqual(evaluate(high, low, True), ("low", "unknown"))
        self.assertEqual(evaluate(high, low, False), ("low", "low"))
        self.assertEqual(evaluate(low, high, False), ("high", "high"))
        self.assertEqual(evaluate(None, low, False), ("unknown", "unknown"))
        low["fraction"] = 0.416
        self.assertEqual(evaluate(high, low, False), ("unknown", "unknown"))

    def test_scores(self):
        v = fractions(self.graph(), 0.375)
        pairs, labels = assess(v, read(HERE / "panel.csv"))
        self.assertEqual(len(labels), 8)
        self.assertTrue(all(z["outcome"] == "unknown" for z in labels))
        choices = read(HERE / "choices.csv")
        out = compare(pairs, choices)
        self.assertEqual(len(out), 13)
        self.assertEqual(
            next(r for r in out if r["rule"] == "lower")["numerical_wins"], 4
        )
        with self.assertRaises(ValueError):
            compare(pairs, choices[:-1])

    def test_replay(self):
        with tempfile.TemporaryDirectory() as td:
            f = Path(td) / "t.csv"
            save(f, [{"a": 2}], True)
            save(f, [{"a": 2}], False)
            with self.assertRaises(ValueError):
                save(f, [{"a": 3}], False)


if __name__ == "__main__":
    unittest.main()
